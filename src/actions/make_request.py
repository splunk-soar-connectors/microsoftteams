# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import json
from urllib.parse import urlsplit

import httpx2
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import MakeRequestOutput
from soar_sdk.auth import OAuthClientError, StaticTokenAuth
from soar_sdk.auth.client import AuthorizationRequiredError
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import MakeRequestParams, Param

from ..asset import Asset
from ..auth import oauth_token_client, validate_oauth_configuration

GRAPH_ROOT_URL = "https://graph.microsoft.com"
ALLOWED_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
RESERVED_HEADERS = {
    "authorization",
    "proxy-authorization",
    "host",
    "content-length",
    "transfer-encoding",
    "connection",
}


class TeamsMakeRequestParams(MakeRequestParams):
    endpoint: str = Param(
        description="Microsoft Graph path starting with /v1.0/ or /beta/.",
        required=True,
    )


def _request_url(endpoint: str, query_parameters: str | None) -> httpx2.URL:
    endpoint = endpoint.strip()
    parts = urlsplit(endpoint)
    if parts.scheme or parts.netloc or parts.fragment or "\\" in endpoint:
        raise ActionFailure("Endpoint must be a relative Microsoft Graph path")
    if any(ord(char) < 32 or ord(char) == 127 for char in endpoint):
        raise ActionFailure("Endpoint contains invalid characters")

    endpoint = "/" + endpoint.lstrip("/")
    if not endpoint.startswith(("/v1.0/", "/beta/")):
        raise ActionFailure("Endpoint must begin with /v1.0/ or /beta/")

    url = httpx2.URL(GRAPH_ROOT_URL + endpoint)
    if not query_parameters:
        return url

    try:
        query = json.loads(query_parameters)
    except json.JSONDecodeError:
        if query_parameters.lstrip().startswith(("{", "[")):
            raise ActionFailure("Query parameters contain invalid JSON") from None
        query = httpx2.QueryParams(query_parameters.lstrip("?"))
    if not isinstance(query, dict | httpx2.QueryParams):
        raise ActionFailure("Query parameters must be a JSON object or query string")
    return url.copy_merge_params(query)


def _request_headers(value: str | None) -> httpx2.Headers:
    headers = httpx2.Headers(
        {"Accept": "application/json", "Content-Type": "application/json"}
    )
    if not value:
        return headers

    try:
        custom_headers = json.loads(value)
    except json.JSONDecodeError:
        raise ActionFailure("Headers must be a JSON object") from None
    if not isinstance(custom_headers, dict):
        raise ActionFailure("Headers must be a JSON object")
    if not all(isinstance(item, str) for item in custom_headers.values()):
        raise ActionFailure("Header values must be strings")
    if any(key.lower() in RESERVED_HEADERS for key in custom_headers):
        raise ActionFailure(
            "Authentication, routing, and framing headers cannot be overridden"
        )
    headers.update(custom_headers)
    return headers


def make_request(
    params: TeamsMakeRequestParams, soar: SOARClient, asset: Asset
) -> MakeRequestOutput:
    """Call a Microsoft Graph endpoint with the configured Teams asset auth."""
    method = params.http_method.upper()
    if method not in ALLOWED_METHODS:
        raise ActionFailure("Unsupported HTTP method")
    if params.timeout is not None and params.timeout <= 0:
        raise ActionFailure("Timeout must be greater than zero")

    url = _request_url(params.endpoint, params.query_parameters)
    headers = _request_headers(params.headers)
    body: str | bytes | None = params.body or None
    if body and "json" in headers.get("Content-Type", "").lower():
        try:
            body = json.dumps(json.loads(body))
        except json.JSONDecodeError:
            raise ActionFailure("Body contains invalid JSON") from None

    try:
        validate_oauth_configuration(asset)
        oauth_client = oauth_token_client(asset)
        auth = StaticTokenAuth(oauth_client.get_valid_token(auto_refresh=True))
        with httpx2.Client(
            timeout=params.timeout or 30, verify=params.verify_ssl
        ) as client:
            response = client.request(
                method,
                url,
                headers=headers,
                content=body,
                auth=auth,
                follow_redirects=False,
            )
            if response.status_code == 401:
                stored_token = oauth_client.get_stored_token()
                if stored_token is not None and stored_token.refresh_token:
                    response = client.request(
                        method,
                        url,
                        headers=headers,
                        content=body,
                        auth=StaticTokenAuth(
                            oauth_client.refresh_token(stored_token.refresh_token)
                        ),
                        follow_redirects=False,
                    )
    except (AuthorizationRequiredError, OAuthClientError, ValueError) as error:
        raise ActionFailure(str(error)) from error
    except httpx2.HTTPError as error:
        raise ActionFailure(
            f"Microsoft Graph request failed ({type(error).__name__})"
        ) from error

    return MakeRequestOutput(
        status_code=response.status_code,
        response_body=response.text,
    )
