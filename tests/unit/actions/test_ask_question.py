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
import pytest

from soar_sdk.exceptions import ActionFailure

from src.actions.ask_question import AskQuestionParams, ask_question


def test_deprecated_ask_question_reports_deferred_sdk_support(asset, soar):
    with pytest.raises(
        ActionFailure,
        match="deferred until the SOAR SDK supports suspended runs",
    ):
        ask_question(
            AskQuestionParams(
                group_id="team-id",
                channel_id="channel-id",
                message="Question?",
                choices="Yes,No",
            ),
            soar,
            asset,
        )
