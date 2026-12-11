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
from src.actions.list_chats import ListChatsOutput, ListChatsParams, list_chats


def test_list_chats_applies_user_and_chat_type_filters(graph, asset, soar):
    # Graph documents GET /me/chats; returning members requires $expand=members.
    # The action currently omits that expansion, so these members are synthetic
    # input for its local filter and do not prove Graph returns them by default:
    # https://learn.microsoft.com/en-us/graph/api/chat-list?view=graph-rest-1.0
    graph.enqueue(
        {
            "value": [
                {
                    "id": "matching-chat",
                    "chatType": "oneOnOne",
                    "members": [{"userId": "target-user"}],
                },
                {
                    "id": "other-chat",
                    "chatType": "group",
                    "members": [{"userId": "target-user"}],
                },
                {
                    "id": "unmatched-chat",
                    "chatType": "oneOnOne",
                    "members": [{"userId": "another-user"}],
                },
            ]
        }
    )

    result = list_chats(
        ListChatsParams(user="target-user", chat_type="oneOnOne"), soar, asset
    )

    assert len(result) == 1
    assert isinstance(result[0], ListChatsOutput)
    assert result[0].id == "matching-chat"
    assert graph.requests[0].method == "GET"
    assert graph.requests[0].url.path == "/v1.0/me/chats"
