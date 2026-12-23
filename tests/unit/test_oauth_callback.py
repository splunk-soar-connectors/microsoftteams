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
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

import httpx2
import pytest
from soar_sdk.auth.client import AuthorizationRequiredError
from soar_sdk.auth.models import OAuthToken

from src import test_connectivity, webhooks
from src.actions.list_teams import list_teams


class WebhookRegistry:
    def __init__(self):
        self.routes = {}

    def enable_webhooks(self, *, default_requires_auth):
        assert default_requires_auth is False

    def webhook(self, route, *, allowed_methods):
        assert allowed_methods == ["GET"]

        def register(handler):
            self.routes[route] = handler
            return handler

        return register

    def get_webhook_url(self, route):
        return f"https://example.test/{route}"


@pytest.fixture
def callback(monkeypatch):
    registry = WebhookRegistry()
    standard_callback = Mock()
    monkeypatch.setattr(
        webhooks, "create_oauth_callback_handler", Mock(return_value=standard_callback)
    )
    client = Mock()
    client.get_pending_session.return_value = SimpleNamespace(
        session_id="session", state="expected"
    )
    monkeypatch.setattr(
        webhooks,
        "authorization_flow",
        Mock(return_value=SimpleNamespace(client=client)),
    )
    webhooks.register_webhooks(registry)
    assert set(registry.routes) == {webhooks.OAUTH_CALLBACK_ROUTE}
    return registry.routes[webhooks.OAUTH_CALLBACK_ROUTE], client, standard_callback


@pytest.mark.parametrize("states", [[], ["wrong"], ["expected", "expected"], ["é"]])
def test_unmatched_error_leaves_pending_session_intact(callback, states):
    handler, client, standard_callback = callback
    result = handler(
        SimpleNamespace(
            asset=object(),
            asset_id="asset",
            query={"state": states, "error": ["access_denied"]},
        )
    )
    assert result.status_code == 400
    assert "Invalid OAuth state" in result.content
    client.complete_session.assert_not_called()
    standard_callback.assert_not_called()


def test_error_without_pending_session_is_rejected(callback):
    handler, client, _ = callback
    client.get_pending_session.return_value = None
    result = handler(
        SimpleNamespace(
            asset=object(),
            asset_id="asset",
            query={"state": ["expected"], "error": ["access_denied"]},
        )
    )
    assert result.status_code == 400
    client.complete_session.assert_not_called()


def test_matched_error_is_recorded(callback):
    handler, client, standard_callback = callback
    result = handler(
        SimpleNamespace(
            asset=object(),
            asset_id="asset",
            query={"state": ["expected"], "error": ["access_denied"]},
        )
    )
    assert result.status_code == 400
    client.complete_session.assert_called_once_with(
        "session", error="access_denied", error_description=None
    )
    standard_callback.assert_not_called()


def test_success_uses_standard_sdk_callback(callback):
    handler, client, standard_callback = callback
    request = SimpleNamespace(
        asset=object(),
        asset_id="asset",
        query={"state": ["expected"], "code": ["synthetic-code"]},
    )
    assert handler(request) is standard_callback.return_value
    standard_callback.assert_called_once_with(request)
    client.complete_session.assert_not_called()


def test_fresh_connectivity_uses_provider_authorization_url(monkeypatch):
    state = {}
    auth_state = Mock()
    auth_state.get_all.side_effect = lambda **_: state.copy()
    auth_state.put_all.side_effect = state.update
    asset = SimpleNamespace(
        auth_state=auth_state,
        client_id="test-client",
        client_secret="fixture-value",  # pragma: allowlist secret
        tenant_id="test-tenant",
        scope="offline_access User.Read",
    )
    soar = Mock()
    soar.get_asset_id.return_value = "test-asset"
    token = OAuthToken(
        access_token="fixture-token", token_type="Bearer", expires_in=3600
    )
    oauth_client = Mock()
    oauth_client.get_valid_token.side_effect = [
        AuthorizationRequiredError("missing token"),
        token,
    ]
    flow = Mock()
    provider_url = "https://login.microsoftonline.com/test-tenant/oauth2/v2.0/authorize?state=synthetic"
    flow.get_authorization_url.return_value = provider_url
    flow.wait_for_authorization.return_value = token
    make_flow = Mock(return_value=flow)
    logs = Mock()
    graph = Mock()
    graph.get.return_value = httpx2.Response(
        200, request=httpx2.Request("GET", "https://graph.microsoft.com/v1.0/me")
    )
    monkeypatch.setattr(
        test_connectivity, "oauth_token_client", Mock(return_value=oauth_client)
    )
    monkeypatch.setattr(test_connectivity, "authorization_flow", make_flow)
    monkeypatch.setattr(test_connectivity.logging, "info", logs)
    monkeypatch.setattr(
        test_connectivity.httpx2, "Client", Mock(return_value=nullcontext(graph))
    )

    callback = "https://example.test/oauth/callback"
    test_connectivity.run_test_connectivity(soar, asset, callback)

    make_flow.assert_called_once_with(asset, "test-asset", callback)
    logs.assert_any_call(provider_url)
    flow.wait_for_authorization.assert_called_once_with()
    graph.get.assert_called_once_with("https://graph.microsoft.com/v1.0/me")
    assert state["oauth"]["token"]["access_token"] == "fixture-token"
    soar.set_message.assert_called_once_with("Test connectivity passed")

    graph.get.reset_mock()
    graph.get.return_value = httpx2.Response(
        200,
        json={"value": [{"id": "fixture-team", "displayName": "QA Team"}]},
        request=httpx2.Request("GET", "https://graph.microsoft.com/beta/groups"),
    )
    teams = list_teams(Mock(), soar, asset)
    assert [(team.id, team.displayName) for team in teams] == [
        ("fixture-team", "QA Team")
    ]
    assert graph.get.call_args.args[0].startswith(
        "https://graph.microsoft.com/beta/groups?"
    )
