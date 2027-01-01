# This source file is microsoftteams_connector.py.
#
# Copyright (c) 2019-2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.
#
#
# Phantom App imports
import asyncio
import grp
import hashlib
import hmac
import json
import os
import pwd
import re
import secrets
import sys
import time
from typing import Any, Optional

import encryption_helper
import phantom.app as phantom
import requests
from botbuilder.core import BotFrameworkAdapter, BotFrameworkAdapterSettings, TurnContext
from botbuilder.schema import Activity, ConversationParameters, ConversationReference
from botbuilder.schema.teams import (
    ChannelInfo,
    TeamInfo,
    TeamsChannelAccount,
    TeamsChannelData,
    TenantInfo,
)
from bs4 import BeautifulSoup
from django.http import HttpResponse
from phantom.action_result import ActionResult
from phantom.base_connector import BaseConnector
from phantom.utils import get_list_from_string

import microsoftteams_consts as consts
from microsoftteams_webhook import create_question_card

try:
    import urllib.parse as urllib
except ImportError:
    import urllib


def _encode_graph_path_segment(value):
    raw_value = str(value)
    canonical_value = raw_value
    for _ in range(5):
        decoded_value = urllib.unquote(canonical_value)
        if decoded_value == canonical_value:
            break
        canonical_value = decoded_value
    if canonical_value in {".", ".."}:
        raise ValueError("Microsoft Graph path identifiers must not be dot segments")
    return urllib.quote(raw_value, safe="")


def _handle_login_redirect(request, key):
    """This function is used to redirect login request to microsoft login page.

    :param request: Data given to REST endpoint
    :param key: Key to search in state file
    :return: response authorization_url/admin_consent_url
    """

    asset_id = request.GET.get("asset_id")
    if not asset_id:
        return HttpResponse(
            "ERROR: Asset ID not found in URL", content_type="text/plain", status=400
        )
    state = _load_app_state(asset_id)
    if not state:
        return HttpResponse("ERROR: Invalid asset_id", content_type="text/plain", status=400)
    nonce_key = "admin_consent_state_nonce" if key == "admin_consent_url" else "oauth_state_nonce"
    presented_nonce = request.GET.get("state_nonce", "")
    stored_nonce = state.get(nonce_key, "")
    if not stored_nonce or not hmac.compare_digest(stored_nonce, presented_nonce):
        return HttpResponse("ERROR: Invalid OAuth state", content_type="text/plain", status=400)
    url = state.get(key)
    if not url:
        return HttpResponse(
            f"App state is invalid, {key} not found.", content_type="text/plain", status=400
        )
    response = HttpResponse(status=302)
    response["Location"] = url
    return response


def _get_error_message_from_exception(e, app_connector):
    """
    Get appropriate error message from the exception.
    :param e: Exception object
    :return: error message
    """

    error_code = None
    error_message = consts.ERROR_MSG_UNAVAILABLE

    app_connector.error_print("Error occurred.", e)

    try:
        if hasattr(e, "args"):
            if len(e.args) > 1:
                error_code = e.args[0]
                error_message = e.args[1]
            elif len(e.args) == 1:
                error_message = e.args[0]
    except Exception as e:
        app_connector.error_print(
            f"Error occurred while fetching exception information. Details: {e!s}"
        )

    if not error_code:
        error_text = f"Error Message: {error_message}"
    else:
        error_text = f"Error Code: {error_code}. Error Message: {error_message}"

    return error_text


def _load_app_state(asset_id, app_connector=None):
    """This function is used to load the current state file.

    :param asset_id: asset_id
    :param app_connector: Object of app_connector class
    :return: state: Current state file as a dictionary
    """

    asset_id = str(asset_id)
    if not asset_id or not asset_id.isalnum():
        if app_connector:
            app_connector.debug_print("In _load_app_state: Invalid asset_id")
        return {}

    app_dir = os.path.dirname(os.path.abspath(__file__))
    state_file = f"{app_dir}/{asset_id}_state.json"
    real_state_file_path = os.path.abspath(state_file)
    if os.path.dirname(real_state_file_path) != app_dir:
        if app_connector:
            app_connector.debug_print("In _load_app_state: Invalid asset_id")
        return {}

    state = {}
    try:
        with open(real_state_file_path) as state_file_obj:
            state_file_data = state_file_obj.read()
            state = json.loads(state_file_data)
    except Exception as e:
        if app_connector:
            error_text = _get_error_message_from_exception(e, app_connector)
            app_connector.debug_print(f"In _load_app_state: {error_text}")

    if app_connector:
        app_connector.debug_print("Loaded state: ", state)

    return state


def _save_app_state(state, asset_id, app_connector=None):
    """This function is used to save current state in file.

    :param state: Dictionary which contains data to write in state file
    :param asset_id: asset_id
    :param app_connector: Object of app_connector class
    :return: status: phantom.APP_SUCCESS|phantom.APP_ERROR
    """

    asset_id = str(asset_id)
    if not asset_id or not asset_id.isalnum():
        if app_connector:
            app_connector.debug_print("In _save_app_state: Invalid asset_id")
        return {}

    app_dir = os.path.split(__file__)[0]
    state_file = f"{app_dir}/{asset_id}_state.json"

    real_state_file_path = os.path.abspath(state_file)
    if os.path.dirname(real_state_file_path) != app_dir:
        if app_connector:
            app_connector.debug_print("In _save_app_state: Invalid asset_id")
        return {}

    if app_connector:
        app_connector.debug_print("Saving state: ", state)

    try:
        with open(real_state_file_path, "w+") as state_file_obj:
            state_file_obj.write(json.dumps(state))
    except Exception as e:
        error_text = _get_error_message_from_exception(e, app_connector)
        if app_connector:
            app_connector.debug_print(f"Unable to save state file: {error_text}")
        print(f"Unable to save state file: {error_text}")
        return phantom.APP_ERROR

    return phantom.APP_SUCCESS


def _handle_login_response(request):
    """This function is used to get the login response of authorization request from microsoft login page.

    :param request: Data given to REST endpoint
    :return: HttpResponse. The response displayed on authorization URL page
    """

    oauth_state = request.GET.get("state")
    if not oauth_state or ":" not in oauth_state:
        return HttpResponse(
            f"ERROR: Asset ID not found in URL\n{json.dumps(request.GET)}",
            content_type="text/plain",
            status=400,
        )

    asset_id, presented_nonce = oauth_state.split(":", 1)
    if not asset_id.isalnum():
        return HttpResponse("ERROR: Invalid OAuth state", content_type="text/plain", status=400)

    state = _load_app_state(asset_id)
    nonce_key = (
        "admin_consent_state_nonce"
        if request.GET.get("admin_consent") is not None
        else "oauth_state_nonce"
    )
    stored_nonce = state.get(nonce_key, "")
    if not stored_nonce or not hmac.compare_digest(stored_nonce, presented_nonce):
        return HttpResponse("ERROR: Invalid OAuth state", content_type="text/plain", status=400)
    state.pop(nonce_key, None)

    # Check for error in URL
    error = request.GET.get("error")
    error_description = request.GET.get("error_description")

    # If there is an error in response
    if error:
        _save_app_state(state, asset_id, None)
        message = f"Error: {error}"
        if error_description:
            message = f"{message} Details: {error_description}"
        return HttpResponse(f"Server returned {message}", content_type="text/plain", status=400)

    code = request.GET.get("code")
    admin_consent = request.GET.get("admin_consent")

    # If none of the code or admin_consent is available
    if not (code or admin_consent):
        _save_app_state(state, asset_id, None)
        return HttpResponse(
            f"Error while authenticating\n{json.dumps(request.GET)}",
            content_type="text/plain",
            status=400,
        )

    # If value of admin_consent is available
    if admin_consent:
        if admin_consent == "True":
            admin_consent = True
        else:
            admin_consent = False

        state["admin_consent"] = admin_consent
        _save_app_state(state, asset_id, None)

        # If admin_consent is True
        if admin_consent:
            return HttpResponse(
                "Admin Consent received. Please close this window.", content_type="text/plain"
            )
        return HttpResponse(
            "Admin Consent declined. Please close this window and try again later.",
            content_type="text/plain",
            status=400,
        )

    # If value of admin_consent is not available, value of code is available
    state["code"] = code
    try:
        state["code"] = MicrosoftTeamConnector().encrypt_state(code, "code")
        state[consts.MSTEAMS_STATE_IS_ENCRYPTED] = True
    except Exception as e:
        return HttpResponse(
            f"{consts.MSTEAMS_ENCRYPTION_ERROR}: {e!s}", content_type="text/plain", status=400
        )
    _save_app_state(state, asset_id, None)

    return HttpResponse(
        "Code received. Please close this window, the action will continue to get new token.",
        content_type="text/plain",
    )


def _handle_rest_request(request, path_parts):
    """Handle requests for authorization.

    :param request: Data given to REST endpoint
    :param path_parts: parts of the URL passed
    :return: dictionary containing response parameters
    """

    if len(path_parts) < 2:
        return HttpResponse(
            "error: True, message: Invalid REST endpoint request",
            content_type="text/plain",
            status=404,
        )

    call_type = path_parts[1]

    # To handle admin_consent request in get_admin_consent action
    if call_type == "admin_consent":
        return _handle_login_redirect(request, "admin_consent_url")

    # To handle authorize request in test connectivity action
    if call_type == "start_oauth":
        return _handle_login_redirect(request, "authorization_url")

    # To handle response from microsoft login page
    if call_type == "result":
        return_val = _handle_login_response(request)
        oauth_state = request.GET.get("state", "")
        asset_id = oauth_state.split(":", 1)[0]
        if return_val.status_code < 400 and asset_id and asset_id.isalnum():
            app_dir = os.path.dirname(os.path.abspath(__file__))
            auth_status_file_path = f"{app_dir}/{asset_id}_{consts.MSTEAMS_TC_FILE}"
            real_auth_status_file_path = os.path.abspath(auth_status_file_path)
            if os.path.dirname(real_auth_status_file_path) != app_dir:
                return HttpResponse(
                    "Error: Invalid asset_id", content_type="text/plain", status=400
                )
            open(auth_status_file_path, "w").close()
            try:
                uid = pwd.getpwnam("apache").pw_uid
                gid = grp.getgrnam("phantom").gr_gid
                os.chown(auth_status_file_path, uid, gid)
                os.chmod(auth_status_file_path, "0664")
            except Exception:
                pass

        return return_val
    return HttpResponse("error: Invalid endpoint", content_type="text/plain", status=404)


def _get_dir_name_from_app_name(app_name):
    """Get name of the directory for the app.

    :param app_name: Name of the application for which directory name is required
    :return: app_name: Name of the directory for the application
    """

    app_name = "".join([x for x in app_name if x.isalnum()])
    app_name = app_name.lower()
    if not app_name:
        app_name = "app_for_phantom"
    return app_name


class RetVal(tuple):
    def __new__(cls, val1, val2):
        return tuple.__new__(RetVal, (val1, val2))


class MicrosoftTeamConnector(BaseConnector):
    def __init__(self):
        super().__init__()

        self._state = None
        self._tenant = None
        self._client_id = None
        self._client_secret = None
        self._access_token = None
        self._refresh_token = None
        self.asset_id = self.get_asset_id()
        self._scope = None

    def encrypt_state(self, encrypt_var, token_name):
        """Handle encryption of token.
        :param encrypt_var: Variable needs to be encrypted
        :return: encrypted variable
        """
        self.debug_print(consts.MSTEAMS_ENCRYPT_TOKEN.format(token_name))  # nosemgrep
        return encryption_helper.encrypt(encrypt_var, self.asset_id)

    def decrypt_state(self, decrypt_var, token_name):
        """Handle decryption of token.
        :param decrypt_var: Variable needs to be decrypted
        :return: decrypted variable
        """
        self.debug_print(consts.MSTEAMS_DECRYPT_TOKEN.format(token_name))  # nosemgrep
        return encryption_helper.decrypt(decrypt_var, self.asset_id)

    def _process_empty_response(self, response, action_result):
        """This function is used to process empty response.

        :param response: response data
        :param action_result: object of Action Result
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message)
        """

        # If response is OK or No-Content
        if response.status_code in [200, 204]:
            return RetVal(phantom.APP_SUCCESS, {})

        return RetVal(
            action_result.set_status(
                phantom.APP_ERROR,
                f"Status code: {response.status_code}. Empty response and no information in the header",
            ),
            None,
        )

    def _process_html_response(self, response, action_result) -> RetVal[bool, Optional[Any]]:
        """This function is used to process html response.

        :param response: response data
        :param action_result: object of Action Result
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message)
        """

        # An html response, treat it like an error
        status_code = response.status_code

        try:
            soup = BeautifulSoup(response.text, "html.parser")
            # Remove the script, style, footer and navigation part from the HTML message
            for element in soup(["script", "style", "footer", "nav"]):
                element.extract()
            error_text = soup.text
            split_lines = error_text.split("\n")
            split_lines = [x.strip() for x in split_lines if x.strip()]
            error_text = "\n".join(split_lines)
        except Exception:
            error_text = "Cannot parse error details"

        message = f"Status Code: {status_code}. Data from server:\n{error_text}\n"

        message = message.replace("{", "{{").replace("}", "}}")

        return RetVal(action_result.set_status(phantom.APP_ERROR, message), None)

    def _process_json_response(self, response, action_result) -> RetVal[bool, Optional[Any]]:
        """This function is used to process json response.

        :param response: response data
        :param action_result: object of Action Result
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message)
        """

        # Try a json parse
        try:
            resp_json = response.json()
        except Exception as e:
            error_text = _get_error_message_from_exception(e, self)
            return RetVal(
                action_result.set_status(
                    phantom.APP_ERROR, f"Unable to parse JSON response. {error_text}"
                ),
                None,
            )

        # Please specify the status codes here
        if 200 <= response.status_code < 399:
            return RetVal(phantom.APP_SUCCESS, resp_json)

        error = resp_json.get("error", {}) if isinstance(resp_json, dict) else {}
        self._graph_token_rejected = (
            response.status_code == 401
            and isinstance(error, dict)
            and error.get("code")
            in {"InvalidAuthenticationToken", "ExpiredAuthenticationToken", "TokenExpired"}
        )

        error_message = response.text.replace("{", "{{").replace("}", "}}")
        message = f"Error from server. Status Code: {response.status_code} Data from server: {error_message}"

        # Show only error message if available
        if isinstance(resp_json.get("error", {}), dict) and resp_json.get("error", {}).get(
            "message"
        ):
            error_message = resp_json["error"]["message"]
            message = f"Error from server. Status Code: {response.status_code} Data from server: {error_message}"

        return RetVal(action_result.set_status(phantom.APP_ERROR, message), None)

    def _process_response(self, response, action_result) -> RetVal[bool, Optional[Any]]:
        """This function is used to process html response.

        :param response: response data
        :param action_result: object of Action Result
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message)
        """

        # Response bodies and headers can contain credentials and must not enter debug logs.
        if hasattr(action_result, "add_debug_data"):
            action_result.add_debug_data({"r_status_code": response.status_code})

        # Process each 'Content-Type' of response separately

        # Process a json response
        if "json" in response.headers.get("Content-Type", ""):
            return self._process_json_response(response, action_result)

        if "text/javascript" in response.headers.get("Content-Type", ""):
            return self._process_json_response(response, action_result)

        # Process an HTML response, Do this no matter what the API talks.
        # There is a high chance of a PROXY in between phantom and the rest of
        # world, in case of errors, PROXY's return HTML, this function parses
        # the error and adds it to the action_result.
        if "html" in response.headers.get("Content-Type", ""):
            return self._process_html_response(response, action_result)

        # it's not content-type that is to be parsed, handle an empty response
        if not response.text:
            return self._process_empty_response(response, action_result)

        # everything else is actually an error at this point
        error_message = response.text.replace("{", "{{").replace("}", "}}")
        message = f"Can't process response from server. Status Code: {response.status_code} Data from server: {error_message}"

        return RetVal(action_result.set_status(phantom.APP_ERROR, message), None)

    def _update_request(
        self, action_result, endpoint, headers=None, params=None, data=None, method="get"
    ) -> tuple[bool, Optional[Any]]:
        """This function is used to update the headers with access_token before making REST call.

        :param endpoint: REST endpoint that needs to appended to the service address
        :param action_result: object of ActionResult class
        :param headers: request headers
        :param params: request parameters
        :param data: request body
        :param method: GET/POST/PUT/DELETE/PATCH (Default will be GET)
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message),
        response obtained by making an API call
        """

        # In pagination, URL of next page contains complete URL
        # So no need to modify them

        if endpoint.startswith(consts.MSTEAMS_MSGRAPH_TEAMS_ENDPOINT):
            endpoint = f"{consts.MSTEAMS_MSGRAPH_BETA_API_BASE_URL}{endpoint}"
        elif not endpoint.startswith(consts.MSTEAMS_MSGRAPH_API_BASE_URL):
            endpoint = f"{consts.MSTEAMS_MSGRAPH_API_BASE_URL}{endpoint}"

        if headers is None:
            headers = {}

        self._client_id = urllib.quote(self._client_id)
        self._tenant = urllib.quote(self._tenant)
        token_data = {
            "client_id": self._client_id,
            "scope": self._scope,
            "client_secret": self._client_secret,
            "grant_type": consts.MSTEAMS_REFRESH_TOKEN_STRING,
            "refresh_token": self._refresh_token,
        }

        expires_at = self._state.get(consts.MSTEAMS_TOKEN_STRING, {}).get("expires_at")
        try:
            if isinstance(expires_at, bool):
                raise ValueError
            expired = (
                self._access_token and expires_at is not None and time.time() >= float(expires_at)
            )
        except (TypeError, ValueError, OverflowError):
            expired = False

        if not self._access_token or expired:
            if not self._refresh_token:
                # If none of the access_token and refresh_token is available
                return action_result.set_status(
                    phantom.APP_ERROR, status_message=consts.MSTEAMS_TOKEN_NOT_AVAILABLE_MSG
                ), None

            # If refresh_token is available and access_token is not available, generate new access_token
            status = self._generate_new_access_token(action_result=action_result, data=token_data)

            if phantom.is_fail(status):
                return action_result.get_status(), None

        headers.update(
            {
                "Authorization": f"Bearer {self._access_token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

        status, resp_json = self._make_rest_call(
            action_result=action_result,
            endpoint=endpoint,
            headers=headers,
            params=params,
            data=data,
            method=method,
        )

        if phantom.is_fail(status):
            if self._graph_token_rejected:
                self.debug_print(consts.MSTEAMS_TOKEN_EXPIRED_MSG)
                token_data["refresh_token"] = self._refresh_token
                status = self._generate_new_access_token(
                    action_result=action_result, data=token_data
                )

                if phantom.is_fail(status):
                    return action_result.get_status(), None

                headers["Authorization"] = f"Bearer {self._access_token}"

                status, resp_json = self._make_rest_call(
                    action_result=action_result,
                    endpoint=endpoint,
                    headers=headers,
                    params=params,
                    data=data,
                    method=method,
                )

                if phantom.is_fail(status):
                    return action_result.get_status(), None
            else:
                return action_result.get_status(), None

        return phantom.APP_SUCCESS, resp_json

    def _get_oauth_config_hash(self):
        config = self.get_config()
        oauth_config = {
            consts.MSTEAMS_CONFIG_TENANT_ID: config.get(consts.MSTEAMS_CONFIG_TENANT_ID),
            consts.MSTEAMS_CONFIG_CLIENT_ID: config.get(consts.MSTEAMS_CONFIG_CLIENT_ID),
            consts.MSTEAMS_CONFIG_CLIENT_SECRET: config.get(consts.MSTEAMS_CONFIG_CLIENT_SECRET),
            consts.MSTEAMS_CONFIG_SCOPE: config.get(consts.MSTEAMS_CONFIG_SCOPE),
        }
        return hashlib.sha256(json.dumps(oauth_config, sort_keys=True).encode("utf-8")).hexdigest()

    def _is_oauth_config_changed(self):
        stored_oauth_config_hash = self._state.get(consts.MSTEAMS_OAUTH_CONFIG_HASH)
        return bool(
            stored_oauth_config_hash and stored_oauth_config_hash != self._get_oauth_config_hash()
        )

    def _save_oauth_config_hash(self):
        self._state[consts.MSTEAMS_OAUTH_CONFIG_HASH] = self._get_oauth_config_hash()
        self.save_state(self._state)
        _save_app_state(self._state, self.get_asset_id(), self)

    def _make_rest_call(
        self,
        endpoint,
        action_result,
        headers=None,
        params=None,
        data=None,
        method="get",
        verify=True,
    ) -> RetVal[bool, Optional[Any]]:
        """Function that makes the REST call to the app.

        :param endpoint: REST endpoint that needs to appended to the service address
        :param action_result: object of ActionResult class
        :param headers: request headers
        :param params: request parameters
        :param data: request body
        :param method: GET/POST/PUT/DELETE/PATCH (Default will be GET)
        :param verify: verify server certificate (Default True)
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message),
        response obtained by making an API call
        """

        resp_json = None
        self._graph_token_rejected = False

        try:
            request_func = getattr(requests, method)
        except AttributeError:
            return RetVal(
                action_result.set_status(phantom.APP_ERROR, f"Invalid method: {method}"), resp_json
            )
        try:
            r = request_func(
                endpoint,
                data=data,
                headers=headers,
                verify=verify,
                params=params,
                timeout=consts.MSTEAMS_DEFAULT_TIMEOUT,
            )
        except Exception as e:
            error_text = _get_error_message_from_exception(e, self)
            return RetVal(
                action_result.set_status(
                    phantom.APP_ERROR, f"Error connecting to server. {error_text}"
                ),
                resp_json,
            )

        return self._process_response(r, action_result)

    def _get_asset_name(self, action_result):
        """Get name of the asset using Phantom URL.

        :param action_result: object of ActionResult class
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message), asset name
        """

        asset_id = self.get_asset_id()
        rest_endpoint = consts.MSTEAMS_PHANTOM_ASSET_INFO_URL.format(asset_id=asset_id)
        url = "{}{}".format(self.get_phantom_base_url() + "rest", rest_endpoint)
        status, resp_json = self._make_rest_call(
            action_result=action_result, endpoint=url, verify=False
        )

        if phantom.is_fail(status):
            return status, None

        asset_name = resp_json.get("name")
        if not asset_name:
            return action_result.set_status(
                phantom.APP_ERROR, f"Asset Name for id: {asset_id} not found.", None
            )
        return phantom.APP_SUCCESS, asset_name

    def _get_phantom_base_url_ms(self, action_result):
        """Get base url of phantom.

        :param action_result: object of ActionResult class
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message),
        base url of phantom
        """
        url = "{}{}".format(
            self.get_phantom_base_url() + "rest", consts.MSTEAMS_PHANTOM_SYS_INFO_URL
        )
        status, resp_json = self._make_rest_call(
            action_result=action_result, endpoint=url, verify=False
        )
        if phantom.is_fail(status):
            return status, None

        phantom_base_url = resp_json.get("base_url")
        if not phantom_base_url:
            return action_result.set_status(
                phantom.APP_ERROR, consts.MSTEAMS_BASE_URL_NOT_FOUND_MSG
            ), None

        phantom_base_url = phantom_base_url.strip("/")

        return phantom.APP_SUCCESS, phantom_base_url

    def _get_app_rest_url(self, action_result):
        """Get URL for making rest calls.

        :param action_result: object of ActionResult class
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS(along with appropriate message),
        URL to make rest calls
        """

        ret_val, phantom_base_url = self._get_phantom_base_url_ms(action_result)
        if phantom.is_fail(ret_val):
            return action_result.get_status(), None

        ret_val, asset_name = self._get_asset_name(action_result)
        if phantom.is_fail(ret_val):
            return action_result.get_status(), None

        self.save_progress(f"Using Phantom base URL as: {phantom_base_url}")
        app_json = self.get_app_json()
        app_name = app_json["name"]

        app_dir_name = _get_dir_name_from_app_name(app_name)
        url_to_app_rest = "{}/rest/handler/{}_{}/{}".format(
            phantom_base_url, app_dir_name, app_json["appid"], asset_name
        )
        return phantom.APP_SUCCESS, url_to_app_rest

    def _generate_new_access_token(self, action_result, data) -> bool:
        """This function is used to generate new access token using the code obtained on authorization.

        :param action_result: object of ActionResult class
        :param data: Data to send in REST call
        :return: status phantom.APP_ERROR/phantom.APP_SUCCESS
        """

        req_url = f"{consts.MSTEAMS_LOGIN_BASE_URL}{consts.MSTEAMS_SERVER_TOKEN_URL.format(tenant_id=self._tenant)}"

        started_at = time.time()
        status, resp_json = self._make_rest_call(
            action_result=action_result,
            endpoint=req_url,
            data=urllib.urlencode(data),
            method="post",
        )
        if phantom.is_fail(status):
            return action_result.get_status()

        try:
            expires_in = resp_json.get("expires_in")
            if isinstance(expires_in, bool):
                raise ValueError
            lifetime = float(expires_in)
            if 0 < lifetime < float("inf"):
                resp_json["expires_at"] = started_at + lifetime
        except (TypeError, ValueError, OverflowError):
            pass

        if not resp_json.get(consts.MSTEAMS_ACCESS_TOKEN_STRING):
            return action_result.set_status(
                phantom.APP_ERROR, "Token response did not include an access token"
            )

        if not resp_json.get(consts.MSTEAMS_REFRESH_TOKEN_STRING) and self._refresh_token:
            resp_json[consts.MSTEAMS_REFRESH_TOKEN_STRING] = self._refresh_token

        self._access_token = resp_json[consts.MSTEAMS_ACCESS_TOKEN_STRING]
        self._refresh_token = resp_json[consts.MSTEAMS_REFRESH_TOKEN_STRING]

        try:
            encrypted_access_token = self.encrypt_state(
                resp_json[consts.MSTEAMS_ACCESS_TOKEN_STRING], "access"
            )
        except Exception as e:
            self.debug_print(
                f"{consts.MSTEAMS_ENCRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
            )
            return action_result.set_status(phantom.APP_ERROR, consts.MSTEAMS_ENCRYPTION_ERROR)

        try:
            encrypted_refresh_token = self.encrypt_state(
                resp_json[consts.MSTEAMS_REFRESH_TOKEN_STRING], "refresh"
            )
        except Exception as e:
            self.debug_print(
                f"{consts.MSTEAMS_ENCRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
            )
            return action_result.set_status(phantom.APP_ERROR, consts.MSTEAMS_ENCRYPTION_ERROR)

        resp_json[consts.MSTEAMS_ACCESS_TOKEN_STRING] = encrypted_access_token
        resp_json[consts.MSTEAMS_REFRESH_TOKEN_STRING] = encrypted_refresh_token

        self._state[consts.MSTEAMS_TOKEN_STRING] = resp_json
        self._state[consts.MSTEAMS_STATE_IS_ENCRYPTED] = True
        self.save_state(self._state)
        _save_app_state(self._state, self.get_asset_id(), self)

        self._state = self.load_state()
        # Scenario -
        #
        # If the corresponding state file doesn't have correct owner, owner group or permissions,
        # the newly generated token is not being saved to state file and automatic workflow for token has been stopped.
        # So we have to check that token from response and token which are saved to state file
        # after successful generation of new token are same or not.

        try:
            if self._access_token != self.decrypt_state(
                self._state.get(consts.MSTEAMS_TOKEN_STRING, {}).get(
                    consts.MSTEAMS_ACCESS_TOKEN_STRING
                ),
                "access",
            ) or self._refresh_token != self.decrypt_state(
                self._state.get(consts.MSTEAMS_TOKEN_STRING, {}).get(
                    consts.MSTEAMS_REFRESH_TOKEN_STRING
                ),
                "refresh",
            ):
                message = "Error occurred while saving the newly generated access or "
                message += "refresh token (in place of the expired token) in the state file."
                message += " Please check the owner, owner group, and the permissions of the state file. The Phantom "
                message += "user should have the correct access rights and "
                message += "ownership for the corresponding state file (refer to readme file for more information)."
                return action_result.set_status(phantom.APP_ERROR, message)
        except Exception as e:
            self.debug_print(
                f"{consts.MSTEAMS_DECRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
            )
            return action_result.set_status(phantom.APP_ERROR, consts.MSTEAMS_DECRYPTION_ERROR)

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message=consts.MSTEAMS_TOKEN_GENERATED_MSG
        )

    def _handle_test_connectivity(self, param):
        """Testing of given credentials and obtaining authorization/admin consent for all other actions.

        :param param: (not used in this method)
        :return: status success/failure
        """
        app_state = {}
        action_result = self.add_action_result(ActionResult(dict(param)))
        self.save_progress(consts.MSTEAMS_MAKING_CONNECTION_MSG)

        if self._access_token or self._refresh_token:
            if self._is_oauth_config_changed():
                self.save_progress(
                    "Asset OAuth configuration changed from last test connectivity run. Starting user authorization flow."
                )
            else:
                self.save_progress(consts.MSTEAMS_CURRENT_USER_INFO_MSG)
                status, _ = self._update_request(
                    action_result=action_result, endpoint=consts.MSTEAMS_MSGRAPH_SELF_ENDPOINT
                )
                if not phantom.is_fail(status):
                    self._save_oauth_config_hash()
                    self.save_progress(consts.MSTEAMS_GOT_CURRENT_USER_INFO_MSG)
                    self.save_progress(consts.MSTEAMS_TEST_CONNECTIVITY_PASSED_MSG)
                    return action_result.set_status(phantom.APP_SUCCESS)

                self.save_progress(
                    "Stored credentials could not be validated. Starting user authorization flow."
                )

        # Get initial REST URL
        ret_val, app_rest_url = self._get_app_rest_url(action_result)
        if phantom.is_fail(ret_val):
            self.save_progress(
                consts.MSTEAMS_REST_URL_NOT_AVAILABLE_MSG.format(error=action_result.get_message())
            )
            return action_result.set_status(
                phantom.APP_ERROR, status_message=consts.MSTEAMS_TEST_CONNECTIVITY_FAILED_MSG
            )

        # Append /result to create redirect_uri
        redirect_uri = f"{app_rest_url}/result"
        app_state["redirect_uri"] = redirect_uri

        self.save_progress(consts.MSTEAMS_OAUTH_URL_MSG)
        self.save_progress(redirect_uri)

        # Authorization URL used to make request for getting code which is used to generate access token
        self._client_id = urllib.quote(self._client_id)
        self._tenant = urllib.quote(self._tenant)
        flow_nonce = secrets.token_hex(16)
        app_state["oauth_state_nonce"] = flow_nonce
        oauth_state = f"{self.get_asset_id()}:{flow_nonce}"
        authorization_url = consts.MSTEAMS_AUTHORIZE_URL.format(
            tenant_id=self._tenant,
            client_id=self._client_id,
            redirect_uri=redirect_uri,
            state=urllib.quote(oauth_state),
            response_type="code",
            scope=self._scope,
        )
        authorization_url = f"{consts.MSTEAMS_LOGIN_BASE_URL}{authorization_url}"

        app_state["authorization_url"] = authorization_url

        # URL which would be shown to the user
        start_query = urllib.urlencode({"asset_id": self.get_asset_id(), "state_nonce": flow_nonce})
        url_for_authorize_request = f"{app_rest_url}/start_oauth?{start_query}"
        _save_app_state(app_state, self.get_asset_id(), self)

        self.save_progress(consts.MSTEAMS_AUTHORIZE_USER_MSG)
        self.save_progress(url_for_authorize_request)  # nosemgrep
        self.save_progress(consts.MSTEAMS_AUTHORIZE_TROUBLESHOOT_MSG)
        self.save_progress(consts.MSTEAMS_AUTHORIZE_WAIT_MSG)

        time.sleep(consts.MSTEAMS_AUTHORIZE_WAIT_TIME)

        # Wait for some while user login to Microsoft
        status = self._wait(action_result=action_result)

        if phantom.is_fail(status):
            self.save_progress(consts.MSTEAMS_TEST_CONNECTIVITY_FAILED_MSG)
            return action_result.get_status()

        # Empty message to override last message of waiting
        self.send_progress("")
        self.save_progress(consts.MSTEAMS_CODE_RECEIVED_MSG)
        self._state = _load_app_state(self.get_asset_id(), self)

        # if code is not available in the state file
        if not self._state or not self._state.get("code"):
            return action_result.set_status(
                phantom.APP_ERROR, status_message=consts.MSTEAMS_TEST_CONNECTIVITY_FAILED_MSG
            )

        if self._state.get(consts.MSTEAMS_STATE_IS_ENCRYPTED):
            try:
                current_code = self.decrypt_state(self._state["code"], "code")
            except Exception as e:
                self.debug_print(
                    f"{consts.MSTEAMS_DECRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
                )
                return action_result.set_status(phantom.APP_ERROR, consts.MSTEAMS_DECRYPTION_ERROR)
        else:
            current_code = self._state["code"]
        self.save_state(self._state)
        _save_app_state(self._state, self.get_asset_id(), self)
        self.save_progress(consts.MSTEAMS_GENERATING_ACCESS_TOKEN_MSG)

        data = {
            "client_id": self._client_id,
            "scope": self._scope,
            "client_secret": self._client_secret,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
            "code": current_code,
        }
        # for first time access, new access token is generated
        ret_val = self._generate_new_access_token(action_result=action_result, data=data)

        if phantom.is_fail(ret_val):
            self.save_progress(consts.MSTEAMS_TEST_CONNECTIVITY_FAILED_MSG)
            return action_result.get_status()

        self.save_progress(consts.MSTEAMS_CURRENT_USER_INFO_MSG)

        url = f"{consts.MSTEAMS_MSGRAPH_API_BASE_URL}{consts.MSTEAMS_MSGRAPH_SELF_ENDPOINT}"
        status, _response = self._update_request(action_result=action_result, endpoint=url)

        if phantom.is_fail(status):
            self.save_progress(consts.MSTEAMS_TEST_CONNECTIVITY_FAILED_MSG)
            return action_result.get_status()

        self._save_oauth_config_hash()
        self.save_progress(consts.MSTEAMS_GOT_CURRENT_USER_INFO_MSG)
        self.save_progress(consts.MSTEAMS_TEST_CONNECTIVITY_PASSED_MSG)
        return action_result.set_status(phantom.APP_SUCCESS)

    def _wait(self, action_result):
        """This function is used to hold the action till user login.

        :param action_result: Object of ActionResult class
        :return: status (success/failed)
        """

        app_dir = os.path.dirname(os.path.abspath(__file__))
        # file to check whether the request has been granted or not
        auth_status_file_path = f"{app_dir}/{self.get_asset_id()}_{consts.MSTEAMS_TC_FILE}"
        time_out = False

        # wait-time while request is being granted
        for _i in range(0, 35):
            if os.path.isfile(auth_status_file_path):
                time_out = True
                os.unlink(auth_status_file_path)
                break
            time.sleep(consts.MSTEAMS_TC_STATUS_SLEEP)

        if not time_out:
            return action_result.set_status(
                phantom.APP_ERROR, status_message="Timeout. Please try again later."
            )
        self.send_progress("Authenticated")
        return phantom.APP_SUCCESS

    def _handle_get_admin_consent(self, param):
        """This function is used to get the consent from admin.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        ret_val, app_rest_url = self._get_app_rest_url(action_result)
        if phantom.is_fail(ret_val):
            return action_result.set_status(
                phantom.APP_ERROR,
                status_message=f"Unable to get the URL to the app's REST Endpoint. Error: {action_result.get_message()}",
            )
        redirect_uri = f"{app_rest_url}/result"

        # Store admin_consent_url to state file so that we can access it from _handle_rest_request
        self._client_id = urllib.quote(self._client_id)
        self._tenant = urllib.quote(self._tenant)
        flow_nonce = secrets.token_hex(16)
        self._state["admin_consent_state_nonce"] = flow_nonce
        oauth_state = f"{self.get_asset_id()}:{flow_nonce}"
        admin_consent_url = consts.MSTEAMS_ADMIN_CONSENT_URL.format(
            tenant_id=self._tenant,
            client_id=self._client_id,
            redirect_uri=redirect_uri,
            state=urllib.quote(oauth_state),
        )
        admin_consent_url = f"{consts.MSTEAMS_LOGIN_BASE_URL}{admin_consent_url}"
        self._state["admin_consent_url"] = admin_consent_url

        consent_query = urllib.urlencode(
            {"asset_id": self.get_asset_id(), "state_nonce": flow_nonce}
        )
        url_to_show = f"{app_rest_url}/admin_consent?{consent_query}"
        _save_app_state(self._state, self.get_asset_id(), self)

        self.save_progress("Waiting to receive the admin consent")
        self.debug_print("Waiting to receive the admin consent")

        self.save_progress(f"{consts.MSTEAMS_ADMIN_CONSENT_MSG}{url_to_show}")
        self.debug_print(f"{consts.MSTEAMS_ADMIN_CONSENT_MSG}{url_to_show}")

        time.sleep(consts.MSTEAMS_AUTHORIZE_WAIT_TIME)

        # Wait till authorization is given or timeout occurred
        status = self._wait(action_result=action_result)
        if phantom.is_fail(status):
            return action_result.get_status()

        self._state = _load_app_state(self.get_asset_id(), self)

        if not self._state or not self._state.get("admin_consent"):
            return action_result.set_status(
                phantom.APP_ERROR, status_message=consts.MSTEAMS_ADMIN_CONSENT_FAILED_MSG
            )

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message=consts.MSTEAMS_ADMIN_CONSENT_PASSED_MSG
        )

    def _handle_list_users(self, param):
        """This function is used to list all the users.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")

        action_result = self.add_action_result(ActionResult(dict(param)))

        endpoint = consts.MSTEAMS_MSGRAPH_LIST_USERS_ENDPOINT

        status, users = self._get_paginated_values(endpoint, action_result)
        if phantom.is_fail(status):
            return action_result.get_status()

        for user in users:
            action_result.add_data(user)

        summary = action_result.update_summary({})
        summary["total_users"] = action_result.get_data_size()

        return action_result.set_status(phantom.APP_SUCCESS)

    def _get_paginated_values(self, endpoint, action_result):
        values = []
        seen_endpoints = set()

        for _ in range(consts.MSTEAMS_MAX_PAGINATION_PAGES):
            if endpoint in seen_endpoints:
                return action_result.set_status(
                    phantom.APP_ERROR, "Microsoft Graph returned a non-progressing nextLink"
                ), None
            seen_endpoints.add(endpoint)

            status, response = self._update_request(endpoint=endpoint, action_result=action_result)
            if phantom.is_fail(status):
                return status, None

            values.extend(response.get("value", []))
            endpoint = response.get(consts.MSTEAMS_NEXT_LINK_STRING)
            if not endpoint:
                return phantom.APP_SUCCESS, values

        return action_result.set_status(
            phantom.APP_ERROR, "Microsoft Graph pagination exceeded the 1000-page limit"
        ), None

    def _verify_parameters(self, group_id, channel_id, action_result) -> bool:
        """This function is used to verify that the provided group_id is valid and channel_id belongs
        to that group_id.

        :param group_id: ID of group
        :param channel_id: ID of channel
        :param action_result: Object of ActionResult class
        :return: status (success/failed)
        """

        endpoint = consts.MSTEAMS_MSGRAPH_LIST_CHANNELS_ENDPOINT.format(
            group_id=_encode_graph_path_segment(group_id)
        )
        status, channels = self._get_paginated_values(endpoint, action_result)
        if phantom.is_fail(status):
            return action_result.get_status()
        channel_list = [channel["id"] for channel in channels]

        if channel_id not in channel_list:
            return action_result.set_status(
                phantom.APP_ERROR,
                status_message=consts.MSTEAMS_INVALID_CHANNEL_MSG.format(
                    channel_id=channel_id, group_id=group_id
                ),
            )

        return phantom.APP_SUCCESS

    def _handle_send_channel_message(self, param: dict) -> str:
        """This function is used to Sends a message to a specified channel in a Microsoft Teams group.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        group_id = param[consts.MSTEAMS_JSON_GROUP_ID]
        channel_id = param[consts.MSTEAMS_JSON_CHANNEL_ID]
        message = param[consts.MSTEAMS_JSON_MSG]

        status = self._verify_parameters(
            group_id=group_id, channel_id=channel_id, action_result=action_result
        )

        if phantom.is_fail(status):
            error_message = action_result.get_message()
            if "teamId" in error_message:
                error_message = error_message.replace("teamId", "'group_id'")
            return action_result.set_status(phantom.APP_ERROR, error_message)

        endpoint = consts.MSTEAMS_MSGRAPH_SEND_CHANNEL_MSG_ENDPOINT.format(
            group_id=_encode_graph_path_segment(group_id),
            channel_id=_encode_graph_path_segment(channel_id),
        )

        data = {"body": {"contentType": "html", "content": message}}

        # make rest call
        status, response = self._update_request(
            endpoint=endpoint, action_result=action_result, method="post", data=json.dumps(data)
        )

        if phantom.is_fail(status):
            error_message = action_result.get_message()
            if "teamId" in error_message:
                error_message = error_message.replace("teamId", "'group_id'")
            return action_result.set_status(phantom.APP_ERROR, error_message)

        action_result.add_data(response)

        return action_result.set_status(phantom.APP_SUCCESS, status_message="Message sent")

    def _handle_ask_question(self, param: dict) -> str:
        """This function is used to Sends a message to a specified channel in a Microsoft Teams group.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        group_id = param.get(consts.MSTEAMS_JSON_GROUP_ID)
        channel_id = param.get(consts.MSTEAMS_JSON_CHANNEL_ID)
        _user_id = param.get(consts.MSTEAMS_JSON_USER_ID)
        message = param[consts.MSTEAMS_JSON_MSG]
        choices = param.get(consts.MSTEAMS_JSON_CHOICES, "")

        choices_split = get_list_from_string(choices)

        card = create_question_card(message, choices_split)
        bot = TeamsChannelAccount(id=self._client_id, name="SOARBot")
        activity = Activity(type="message", attachments=[card])

        status = self._verify_parameters(
            group_id=group_id, channel_id=channel_id, action_result=action_result
        )

        if phantom.is_fail(status):
            error_message = action_result.get_message()
            if "teamId" in error_message:
                error_message = error_message.replace("teamId", "'group_id'")
            return action_result.set_status(phantom.APP_ERROR, error_message)

        channel_data = TeamsChannelData(
            channel=ChannelInfo(id=channel_id),
            team=TeamInfo(id=group_id),
            tenant=TenantInfo(id=self._tenant),
        )
        parameters = ConversationParameters(
            channel_data=channel_data,
            tenant_id=self._tenant,
            bot=bot,
            activity=activity,
        )
        reference = ConversationReference(channel_id=channel_id)

        adapter = BotFrameworkAdapter(
            BotFrameworkAdapterSettings(app_id=self._client_id, app_password=self._client_secret)
        )

        async def handle_create_conversation(turn_context: TurnContext) -> Activity:
            return turn_context.activity

        activity: Activity = asyncio.run(
            adapter.create_conversation(
                reference=reference,
                conversation_parameters=parameters,
                service_url="https://smba.trafficmanager.net/teams",
                logic=handle_create_conversation,
            )
        )

        self.save_progress(f"Sent message to channel with activity ID: {activity.id}")
        conversation_id = getattr(getattr(activity, "conversation", None), "id", None)
        if not conversation_id:
            return action_result.set_status(
                phantom.APP_ERROR, "Microsoft Teams did not return a conversation identifier"
            )
        action_result.update_summary({"expected_conversation_id": conversation_id})
        suspend_token = self.suspend_run(activity.id)
        self.save_progress(f"Delegated action to webhook with token: {suspend_token}")
        return True

    def _handle_list_channels(self, param):
        """This function is used to list all the channels of the particular group.

        :param param: Dictionary of input parameters
        :return: status phantom.APP_SUCCESS/phantom.APP_ERROR
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        group_id = param[consts.MSTEAMS_JSON_GROUP_ID]

        endpoint = consts.MSTEAMS_MSGRAPH_LIST_CHANNELS_ENDPOINT.format(
            group_id=_encode_graph_path_segment(group_id)
        )

        status, channels = self._get_paginated_values(endpoint, action_result)
        if phantom.is_fail(status):
            error_message = action_result.get_message()
            if "teamId" in error_message:
                error_message = error_message.replace("teamId", "'group_id'")
            return action_result.set_status(phantom.APP_ERROR, error_message)

        for channel in channels:
            action_result.add_data(channel)

        summary = action_result.update_summary({})
        summary["total_channels"] = action_result.get_data_size()

        return action_result.set_status(phantom.APP_SUCCESS)

    def _handle_list_groups(self, param):
        """This function is used to list all the groups for Microsoft Team.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))
        endpoint = consts.MSTEAMS_MSGRAPH_GROUPS_ENDPOINT

        status, groups = self._get_paginated_values(endpoint, action_result)
        if phantom.is_fail(status):
            return action_result.get_status()

        for group in groups:
            action_result.add_data(group)

        summary = action_result.update_summary({})
        summary["total_groups"] = action_result.get_data_size()

        return action_result.set_status(phantom.APP_SUCCESS)

    def _handle_list_teams(self, param):
        """This function is used to list all the teams for Microsoft Team.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))
        endpoint = consts.MSTEAMS_MSGRAPH_TEAMS_ENDPOINT

        status, teams = self._get_paginated_values(endpoint, action_result)
        if phantom.is_fail(status):
            return action_result.get_status()

        for team in teams:
            action_result.add_data(team)

        summary = action_result.update_summary({})
        summary["total_teams"] = action_result.get_data_size()

        return action_result.set_status(phantom.APP_SUCCESS)

    def _handle_create_meeting(self, param):
        """This function is used to create meeting for Microsoft Teams.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        use_calendar = param.get(consts.MSTEAMS_JSON_CALENDAR, False)
        subject = param.get(consts.MSTEAMS_JSON_SUBJECT)
        data = {}
        if subject:
            data.update({"subject": subject})
        if not use_calendar:
            endpoint = consts.MSTEAMS_MSGRAPH_ONLINE_MEETING_ENDPOINT
        else:
            endpoint = consts.MSTEAMS_MSGRAPH_CALENDER_EVENT_ENDPOINT
            description = param.get(consts.MSTEAMS_JSON_DESCRIPTION)
            start_time = param.get(consts.MSTEAMS_JSON_START_TIME)
            end_time = param.get(consts.MSTEAMS_JSON_END_TIME)
            attendees = param.get(consts.MSTEAMS_JSON_ATTENDEES)
            attendees_list = []
            if attendees:
                attendees = [value.strip() for value in attendees.split(",")]
                attendees = list(filter(None, attendees))
                for attendee in attendees:
                    attendee_dict = {"emailAddress": {"address": attendee}}
                    attendees_list.append(attendee_dict)
            data.update({"isOnlineMeeting": True})
            if description:
                data.update({"body": {"content": description}})
            if start_time:
                data.update({"start": {"dateTime": start_time, "timeZone": self._timezone}})
            if end_time:
                data.update({"end": {"dateTime": end_time, "timeZone": self._timezone}})
            if attendees_list:
                data.update({"attendees": attendees_list})
        # make rest call
        status, response = self._update_request(
            endpoint=endpoint, action_result=action_result, method="post", data=json.dumps(data)
        )

        if phantom.is_fail(status):
            return action_result.get_status()

        action_result.add_data(response)

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message="Meeting Created Successfully"
        )

    def _handle_get_channel_message(self, param: dict) -> str:
        """This function is used to get message from specified channel in a Microsoft Teams group.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        group_id = param[consts.MSTEAMS_JSON_GROUP_ID]
        channel_id = param[consts.MSTEAMS_JSON_CHANNEL_ID]
        message_id = param[consts.MSTEAMS_JSON_MSG_ID]

        status = self._verify_parameters(
            group_id=group_id, channel_id=channel_id, action_result=action_result
        )

        if phantom.is_fail(status):
            error_message = action_result.get_message()
            if "teamId" in error_message:
                error_message = error_message.replace("teamId", "'group_id'")
            return action_result.set_status(phantom.APP_ERROR, error_message)

        endpoint = consts.MSTEAMS_MSGRAPH_GET_CHANNEL_MSG_ENDPOINT.format(
            group_id=_encode_graph_path_segment(group_id),
            channel_id=_encode_graph_path_segment(channel_id),
            message_id=_encode_graph_path_segment(message_id),
        )

        # make rest call
        ret_val, response = self._update_request(
            endpoint=endpoint, action_result=action_result, method="get"
        )

        if phantom.is_fail(ret_val):
            error_message = action_result.get_message()
            if "teamId" in error_message:
                error_message = error_message.replace("teamId", "'group_id'")
            return action_result.set_status(phantom.APP_ERROR, error_message)

        action_result.add_data(response)

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message="Message successfully retrieved"
        )

    def _handle_get_chat_message(self, param: dict) -> str:
        """This function is used to get the message from the specified chat.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        chat_id = param[consts.MSTEAMS_JSON_CHAT_ID]
        message_id = param[consts.MSTEAMS_JSON_MSG_ID]

        endpoint = consts.MSTEAMS_MSGRAPH_GET_CHAT_MSG_ENDPOINT.format(
            chat_id=_encode_graph_path_segment(chat_id),
            message_id=_encode_graph_path_segment(message_id),
        )

        # make rest call
        ret_val, response = self._update_request(
            endpoint=endpoint, action_result=action_result, method="get"
        )

        if phantom.is_fail(ret_val):
            return action_result.set_status(phantom.APP_ERROR, action_result.get_message())

        action_result.add_data(response)

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message="Message successfully retrieved"
        )

    def _handle_get_response(self, param: dict) -> str:
        """This function is used to get reply messages from chat.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        chat_id = param[consts.MSTEAMS_JSON_CHAT_ID]
        message_id = param[consts.MSTEAMS_JSON_MSG_ID]

        endpoint = consts.MSTEAMS_MSGRAPH_SEND_DIRECT_MSG_ENDPOINT.format(
            chat_id=_encode_graph_path_segment(chat_id)
        )

        endpoint += "?$orderby=createdDateTime+desc&$top=50"

        all_replies = []
        seen_endpoints = {endpoint}
        page_count = 0

        while True:
            page_count += 1
            # make rest call
            ret_val, response = self._update_request(
                endpoint=endpoint, action_result=action_result, method="get"
            )

            if phantom.is_fail(ret_val):
                return action_result.set_status(phantom.APP_ERROR, action_result.get_message())

            replies = response.get("value", [])

            if not replies:
                return action_result.set_status(phantom.APP_ERROR, action_result.get_message())

            message_list = []

            try:
                for reply in replies:
                    message_list.append(reply.get("id"))
                    attachments = reply.get("attachments", [])
                    attachment_count = len(attachments)

                    if attachment_count > 0:
                        attachment_ids = [attachment.get("id") for attachment in attachments]

                        if message_id in attachment_ids:
                            reply["contain_attachment"] = "Yes" if attachment_count > 1 else "No"
                            all_replies.append(reply)

            except Exception as exc:
                return action_result.set_status(phantom.APP_ERROR, f"An error occurred: {exc}")

            if message_id in message_list:
                break

            if response.get(consts.MSTEAMS_NEXT_LINK_STRING):
                next_endpoint = response.get(consts.MSTEAMS_NEXT_LINK_STRING)
                if page_count >= consts.MSTEAMS_MAX_PAGINATION_PAGES:
                    return action_result.set_status(
                        phantom.APP_ERROR, "Microsoft Graph pagination exceeded the 1000-page limit"
                    )
                if next_endpoint in seen_endpoints:
                    return action_result.set_status(
                        phantom.APP_ERROR, "Microsoft Graph returned a non-progressing nextLink"
                    )
                seen_endpoints.add(next_endpoint)
                endpoint = next_endpoint
            else:
                break

        if not all_replies:
            return action_result.set_status(
                phantom.APP_ERROR,
                f"get response action did not find reply for {message_id} message",
            )

        for reply in all_replies:
            try:
                body = reply.get("body")

                if body is None or body.get("content") is None:
                    continue

                text = re.findall(r"</attachment>\n(.*?)\n<p>", body.get("content"))
                reply.get("body")["message_reply"] = "".join(text).strip()
                action_result.add_data(reply)

            except Exception as exc:
                return action_result.set_status(
                    phantom.APP_ERROR, f"Cannot find message text in body.content object. {exc}"
                )

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message="Successfully found a reply to the message"
        )

    def _handle_list_chats(self, param):
        """This function is used to list all chats for the current user with optional filters.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        user_filter = param.get(consts.MSTEAMS_JSON_USER_FILTER)
        chat_type_filter = param.get(consts.MSTEAMS_JSON_CHAT_TYPE_FILTER)

        if chat_type_filter and chat_type_filter not in consts.MSTEAMS_VALID_CHAT_TYPES:
            return action_result.set_status(phantom.APP_ERROR, "Invalid chat type filter")

        endpoint = consts.MSTEAMS_MSGRAPH_LIST_CHATS_ENDPOINT

        status, chats = self._get_paginated_values(endpoint, action_result)
        if phantom.is_fail(status):
            return action_result.get_status()

        for chat in chats:
            # Filters
            if chat_type_filter and chat_type_filter != chat.get("chatType", ""):
                continue

            if user_filter:
                user_match = False
                for member in chat.get("members", []):
                    user_id = member.get("userId", "")
                    email = member.get("email", "")
                    if user_filter in user_id or user_filter in email:
                        user_match = True
                        break
                if not user_match:
                    continue

            action_result.add_data(chat)

        summary = action_result.update_summary({})
        summary["total_chats"] = action_result.get_data_size()

        return action_result.set_status(phantom.APP_SUCCESS)

    def _send_chat_message(self, action_result, chat_id, message):
        """This function is used to send a message to a chat.

        :param action_result: ActionResult object
        :param chat_id: ID of desired chat
        :param message: Message to be sent
        :return: status success/failure
        """
        endpoint = consts.MSTEAMS_MSGRAPH_SEND_DIRECT_MSG_ENDPOINT.format(
            chat_id=_encode_graph_path_segment(chat_id)
        )

        data = {"body": {"contentType": "html", "content": message}}

        # make rest call
        status, response = self._update_request(
            endpoint=endpoint, action_result=action_result, method="post", data=json.dumps(data)
        )

        if phantom.is_fail(status):
            return action_result.get_status(), None

        return phantom.APP_SUCCESS, response

    def _handle_send_chat_message(self, param):
        """This function is used to send a message to a chat.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        chat_id = param[consts.MSTEAMS_JSON_CHAT_ID]

        message = param[consts.MSTEAMS_JSON_MSG]

        status, response = self._send_chat_message(action_result, chat_id, message)

        if phantom.is_fail(status):
            return action_result.get_status()

        action_result.add_data(response)

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message="Message sent to chat successfully"
        )

    def _handle_send_direct_message(self, param):
        """This function is used to send a direct message to a user.

        :param param: Dictionary of input parameters
        :return: status success/failure
        """

        self.save_progress(f"In action handler for: {self.get_action_identifier()}")
        action_result = self.add_action_result(ActionResult(dict(param)))

        user_id = param[consts.MSTEAMS_JSON_USER_ID]
        message = param[consts.MSTEAMS_JSON_MSG]

        # Get our ID
        status, me_response = self._update_request(
            endpoint=consts.MSTEAMS_MSGRAPH_LIST_ME_ENDPOINT, action_result=action_result
        )

        if phantom.is_fail(status):
            return action_result.set_status(
                phantom.APP_ERROR, "Failed to retrieve current user information"
            )

        current_user_id = me_response.get("id")
        if not current_user_id:
            return action_result.set_status(phantom.APP_ERROR, "Failed to retrieve current user ID")

        # Get chats and find our 1:1 with user
        status, response = self._update_request(
            endpoint=consts.MSTEAMS_MSGRAPH_LIST_CHATS_ENDPOINT, action_result=action_result
        )

        if phantom.is_fail(status):
            return action_result.get_status()

        chat_id = None
        for chat in response.get("value", []):
            if chat.get("chatType") == "oneOnOne":
                members = chat.get("members", [])
                if len(members) == 2 and any(member.get("userId") == user_id for member in members):
                    chat_id = chat.get("id")
                    break

        if not chat_id:
            # Create new chat if none exists
            create_chat_endpoint = "/chats"
            create_chat_data = {
                "chatType": "oneOnOne",
                "members": [
                    {
                        "@odata.type": "#microsoft.graph.aadUserConversationMember",
                        "roles": ["owner"],
                        "user@odata.bind": f"https://graph.microsoft.com/v1.0/users/{_encode_graph_path_segment(current_user_id)}",
                    },
                    {
                        "@odata.type": "#microsoft.graph.aadUserConversationMember",
                        "roles": ["owner"],
                        "user@odata.bind": f"https://graph.microsoft.com/v1.0/users/{_encode_graph_path_segment(user_id)}",
                    },
                ],
            }
            status, response = self._update_request(
                endpoint=create_chat_endpoint,
                action_result=action_result,
                method="post",
                data=json.dumps(create_chat_data),
            )

            if phantom.is_fail(status):
                return action_result.get_status()

            chat_id = response.get("id")

        # Send chat message now
        status, response = self._send_chat_message(action_result, chat_id, message)

        if phantom.is_fail(status):
            return action_result.get_status()

        action_result.add_data(response)

        return action_result.set_status(
            phantom.APP_SUCCESS, status_message="Message sent to user successfully"
        )

    def handle_action(self, param):
        """This function gets current action identifier and calls member function of its own to handle the action.

        :param param: dictionary which contains information about the actions to be executed
        :return: status success/failure
        """

        self.debug_print("action_id", self.get_action_identifier())

        # Dictionary mapping each action with its corresponding actions
        action_mapping = {
            "test_connectivity": self._handle_test_connectivity,
            "send_channel_message": self._handle_send_channel_message,
            "ask_question": self._handle_ask_question,
            "send_direct_message": self._handle_send_direct_message,
            "send_chat_message": self._handle_send_chat_message,
            "list_groups": self._handle_list_groups,
            "list_teams": self._handle_list_teams,
            "list_users": self._handle_list_users,
            "list_channels": self._handle_list_channels,
            "get_admin_consent": self._handle_get_admin_consent,
            "create_meeting": self._handle_create_meeting,
            "get_channel_message": self._handle_get_channel_message,
            "get_chat_message": self._handle_get_chat_message,
            "get_response": self._handle_get_response,
            "list_chats": self._handle_list_chats,
        }

        action = self.get_action_identifier()
        action_execution_status = phantom.APP_SUCCESS

        if action in action_mapping:
            action_function = action_mapping[action]
            action_execution_status = action_function(param)

        return action_execution_status

    def initialize(self):
        """This is an optional function that can be implemented by the AppConnector derived class. Since the
        configuration dictionary is already validated by the time this function is called, it's a good place to do any
        extra initialization of any internal modules. This function MUST return a value of either phantom.APP_SUCCESS or
        phantom.APP_ERROR. If this function returns phantom.APP_ERROR, then AppConnector::handle_action will not get
        called.
        """

        self._state = self.load_state()
        if not isinstance(self._state, dict):
            self.debug_print("Resetting the state file with the default format")
            self._state = {"app_version": self.get_app_json().get("app_version")}
            return self.set_status(phantom.APP_ERROR, consts.MSTEAMS_STATE_FILE_CORRUPT_ERROR)

        # Fetching the Python major version
        try:
            self._python_version = int(sys.version_info[0])
        except Exception:
            return self.set_status(
                phantom.APP_ERROR,
                "Error occurred while getting the Phantom server's Python major version.",
            )

        # get the asset config
        config = self.get_config()

        self._tenant = config[consts.MSTEAMS_CONFIG_TENANT_ID]
        self._client_id = config[consts.MSTEAMS_CONFIG_CLIENT_ID]
        self._client_secret = config[consts.MSTEAMS_CONFIG_CLIENT_SECRET]
        self._access_token = self._state.get(consts.MSTEAMS_TOKEN_STRING, {}).get(
            consts.MSTEAMS_ACCESS_TOKEN_STRING
        )
        self._refresh_token = self._state.get(consts.MSTEAMS_TOKEN_STRING, {}).get(
            consts.MSTEAMS_REFRESH_TOKEN_STRING
        )
        self._scope = config[consts.MSTEAMS_CONFIG_SCOPE]
        if self._state.get(consts.MSTEAMS_STATE_IS_ENCRYPTED):
            try:
                if self._access_token:
                    self._access_token = self.decrypt_state(self._access_token, "access")
            except Exception as e:
                self.debug_print(
                    f"{consts.MSTEAMS_DECRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
                )
                return self.set_status(phantom.APP_ERROR, consts.MSTEAMS_DECRYPTION_ERROR)

            try:
                if self._refresh_token:
                    self._refresh_token = self.decrypt_state(self._refresh_token, "refresh")
            except Exception as e:
                self.debug_print(
                    f"{consts.MSTEAMS_DECRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
                )
                return self.set_status(phantom.APP_ERROR, consts.MSTEAMS_DECRYPTION_ERROR)
        self._timezone = config.get(consts.MSTEAMS_CONFIG_TIMEZONE)
        return phantom.APP_SUCCESS

    def finalize(self):
        """This function gets called once all the param dictionary elements are looped over and no more handle_action
        calls are left to be made. It gives the AppConnector a chance to loop through all the results that were
        accumulated by multiple handle_action function calls and create any summary if required. Another usage is
        cleanup, disconnect from remote devices, etc.

        :return: status (success/failure)
        """
        try:
            if self._state.get(consts.MSTEAMS_TOKEN_STRING, {}).get(
                consts.MSTEAMS_ACCESS_TOKEN_STRING
            ):
                self._state[consts.MSTEAMS_TOKEN_STRING][consts.MSTEAMS_ACCESS_TOKEN_STRING] = (
                    self.encrypt_state(self._access_token, "access")
                )
        except Exception as e:
            self.debug_print(
                f"{consts.MSTEAMS_ENCRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
            )
            return self.set_status(phantom.APP_ERROR, consts.MSTEAMS_ENCRYPTION_ERROR)

        try:
            if self._state.get(consts.MSTEAMS_TOKEN_STRING, {}).get(
                consts.MSTEAMS_REFRESH_TOKEN_STRING
            ):
                self._state[consts.MSTEAMS_TOKEN_STRING][consts.MSTEAMS_REFRESH_TOKEN_STRING] = (
                    self.encrypt_state(self._refresh_token, "refresh")
                )
        except Exception as e:
            self.debug_print(
                f"{consts.MSTEAMS_ENCRYPTION_ERROR}: {_get_error_message_from_exception(e, self)}"
            )
            return self.set_status(phantom.APP_ERROR, consts.MSTEAMS_ENCRYPTION_ERROR)
        self._state[consts.MSTEAMS_STATE_IS_ENCRYPTED] = True
        # Save the state, this data is saved across actions and app upgrades
        self.save_state(self._state)
        _save_app_state(self._state, self.get_asset_id(), self)
        return phantom.APP_SUCCESS


if __name__ == "__main__":
    import argparse

    import pudb

    pudb.set_trace()

    argparser = argparse.ArgumentParser()

    argparser.add_argument("input_test_json", help="Input Test JSON file")
    argparser.add_argument("-u", "--username", help="username", required=False)
    argparser.add_argument("-p", "--password", help="password", required=False)
    argparser.add_argument(
        "-v", "--verify", action="store_true", help="verify", required=False, default=False
    )

    args = argparser.parse_args()
    session_id = None

    username = args.username
    password = args.password
    verify = args.verify

    if username is not None and password is None:
        # User specified a username but not a password, so ask
        import getpass

        password = getpass.getpass("Password: ")

    if username and password:
        try:
            print("Accessing the Login page")
            r = requests.get(
                BaseConnector._get_phantom_base_url() + "login",
                verify=verify,
                timeout=consts.MSTEAMS_DEFAULT_TIMEOUT,
            )
            csrftoken = r.cookies["csrftoken"]

            data = dict()
            data["username"] = username
            data["password"] = password
            data["csrfmiddlewaretoken"] = csrftoken

            headers = dict()
            headers["Cookie"] = f"csrftoken={csrftoken}"
            headers["Referer"] = BaseConnector._get_phantom_base_url() + "login"

            print("Logging into Platform to get the session id")
            r2 = requests.post(
                BaseConnector._get_phantom_base_url() + "login",
                verify=verify,
                data=data,
                headers=headers,
                timeout=consts.MSTEAMS_DEFAULT_TIMEOUT,
            )
            session_id = r2.cookies["sessionid"]
        except Exception as e:
            print(f"Unable to get session id from the platfrom. Error: {e!s}")
            sys.exit(1)

    if len(sys.argv) < 2:
        print("No test json specified as input")
        sys.exit(0)

    with open(sys.argv[1]) as f:
        in_json = f.read()
        in_json = json.loads(in_json)
        print(json.dumps(in_json, indent=4))

        connector = MicrosoftTeamConnector()
        connector.print_progress_message = True

        if session_id is not None:
            in_json["user_session_token"] = session_id

        ret_val = connector._handle_action(json.dumps(in_json), None)
        print(json.dumps(json.loads(ret_val), indent=4))

    sys.exit(0)
