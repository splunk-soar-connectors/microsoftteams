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
from urllib.parse import parse_qs, urlsplit

from soar_sdk.params import Params

from src.actions.get_admin_consent import make_admin_consent_action


def test_admin_consent_action_uses_callback_and_persists_result(asset, soar):
    def simulate_consent_callback(message):
        if message.startswith("Open this URL"):
            state = asset.cache_state.get_all()
            state["microsoftteams_admin_consent_received"] = True
            asset.cache_state.put_all(state)

    soar.on_message = simulate_consent_callback
    action = make_admin_consent_action(
        lambda: "https://soar.example.test/oauth/callback"
    )

    result = action(Params(), soar, asset)

    assert result.get_status() is True
    consent_url = soar.messages[0].split(": ", maxsplit=1)[1]
    parsed_url = urlsplit(consent_url)
    query = parse_qs(parsed_url.query)
    assert parsed_url.path == "/unit-test-tenant/adminconsent"
    assert query["client_id"] == ["unit-test-client"]
    assert query["redirect_uri"] == ["https://soar.example.test/oauth/callback"]
    assert query["state"][0].startswith("unit-test-asset:")
    assert soar.messages[-1] == "Admin consent Received"
