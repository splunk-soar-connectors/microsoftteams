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
from tests.support import required_fields_as_null

from src.actions.send_direct_message import (
    SendDirectMessageOutput,
    SendDirectMessageParams,
    send_direct_message,
)


def test_send_direct_message_reuses_existing_one_to_one_chat(graph, asset, soar):
    # Graph requires $expand=members to return members on GET /me/chats. This
    # fixture supplies members to cover the connector's existing-chat branch;
    # the action does not request that expansion, so it is synthetic test input.
    # The message route/body is documented here:
    # https://learn.microsoft.com/en-us/graph/api/chat-list?view=graph-rest-1.0
    # https://learn.microsoft.com/en-us/graph/api/chat-post-messages?view=graph-rest-1.0
    graph.enqueue({"id": "current-user"})
    graph.enqueue(
        {
            "value": [
                {
                    "id": "existing-chat",
                    "chatType": "oneOnOne",
                    "members": [{"userId": "current-user"}, {"userId": "target-user"}],
                }
            ]
        }
    )
    graph.enqueue(required_fields_as_null(SendDirectMessageOutput))

    result = send_direct_message(
        SendDirectMessageParams(user_id="target-user", message="Hello"), soar, asset
    )

    assert isinstance(result, SendDirectMessageOutput)
    assert [request.url.path for request in graph.requests] == [
        "/v1.0/me",
        "/v1.0/me/chats",
        "/v1.0/chats/existing-chat/messages",
    ]
    assert graph.requests[-1].method == "POST"
    assert (
        graph.requests[-1].content
        == b'{"body":{"contentType":"html","content":"Hello"}}'
    )
