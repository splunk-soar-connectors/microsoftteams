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

from src.actions.make_request import TeamsMakeRequestParams, make_request


def test_make_request_sends_configured_graph_request(graph, asset, soar):
    # Graph creates a one-to-one chat at POST /chats with chatType and members:
    # https://learn.microsoft.com/en-us/graph/api/chat-post?view=graph-rest-1.0
    chat_body = {
        "chatType": "oneOnOne",
        "members": [
            {
                "@odata.type": "#microsoft.graph.aadUserConversationMember",
                "roles": ["owner"],
                "user@odata.bind": "https://graph.microsoft.com/v1.0/users('first-user')",
            },
            {
                "@odata.type": "#microsoft.graph.aadUserConversationMember",
                "roles": ["owner"],
                "user@odata.bind": "https://graph.microsoft.com/v1.0/users('second-user')",
            },
        ],
    }
    graph.enqueue({"id": "new-chat"}, status_code=201)

    result = make_request(
        TeamsMakeRequestParams(
            http_method="POST",
            endpoint="/v1.0/chats",
            headers='{"X-Test-Header": "test-value"}',
            body=json.dumps(chat_body),
        ),
        soar,
        asset,
    )

    assert result.status_code == 201
    assert json.loads(result.response_body) == {"id": "new-chat"}
    request = graph.requests[0]
    assert request.method == "POST"
    assert request.url.path == "/v1.0/chats"
    assert request.headers["X-Test-Header"] == "test-value"
    assert json.loads(request.content) == chat_body
