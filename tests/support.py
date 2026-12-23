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
from soar_sdk.asset_state import AssetState
from soar_sdk.auth.models import OAuthState, OAuthToken

from src.asset import Asset
from src.auth import save_oauth_configuration_hash


class MemoryBackend:
    def __init__(self):
        self.state = {}

    def load_state(self):
        return self.state

    def save_state(self, state):
        self.state = state

    def reload_state_from_file(self, asset_id):
        assert asset_id == "unit-test-asset"


class SoarRecorder:
    def __init__(self):
        self.messages = []
        self.summaries = []
        self.on_message = None

    def set_message(self, message):
        self.messages.append(message)
        if self.on_message is not None:
            self.on_message(message)

    def set_summary(self, summary):
        self.summaries.append(summary)

    def get_asset_id(self):
        return "unit-test-asset"


def create_asset():
    configured = Asset(
        client_id="unit-test-client",
        client_secret="unit-test-secret",  # pragma: allowlist secret
        tenant_id="unit-test-tenant",
    )
    auth_state = AssetState(
        backend=MemoryBackend(),
        state_key="auth",
        asset_id="unit-test-asset",
        encrypted=False,
    )
    cache_state = AssetState(
        backend=MemoryBackend(),
        state_key="cache",
        asset_id="unit-test-asset",
        encrypted=False,
    )
    object.__setattr__(configured, "_auth_state", auth_state)
    object.__setattr__(configured, "_cache_state", cache_state)
    token_state = OAuthState(
        token=OAuthToken(access_token="unit-test-access-token", expires_in=3600),
        client_id=configured.client_id,
    )
    configured.auth_state.put_all(
        {"oauth": token_state.model_dump(mode="json", exclude_none=True)}
    )
    save_oauth_configuration_hash(configured)
    return configured


def required_fields_as_null(model):
    # These nulls only satisfy the SDK output model in response-parsing tests;
    # they are not claimed to be a complete Graph response example.
    return {
        field.alias or name: None
        for name, field in model.model_fields.items()
        if field.is_required()
    }
