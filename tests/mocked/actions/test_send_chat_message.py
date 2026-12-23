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

from src.actions.send_chat_message import (
    SendChatMessageOutput,
    SendChatMessageParams,
    send_chat_message,
)


def test_send_chat_message_posts_html_body(graph, asset, soar):
    # Graph documents POST /chats/{chat-id}/messages and a 201 chatMessage
    # response: https://learn.microsoft.com/en-us/graph/api/chat-post-messages?view=graph-rest-1.0
    response = required_fields_as_null(SendChatMessageOutput)
    response.update(
        {
            "id": "message-id",
            "chatId": "chat-id",
            "createdDateTime": "2030-01-01T10:00:00Z",
            "messageType": "message",
            "body": {"contentType": "html", "content": "<p>Hello</p>"},
        }
    )
    graph.enqueue(response, status_code=201)

    result = send_chat_message(
        SendChatMessageParams(chat_id="chat-id", message="<p>Hello</p>"), soar, asset
    )

    assert isinstance(result, SendChatMessageOutput)
    request = graph.requests[0]
    assert request.method == "POST"
    assert request.url.path == "/v1.0/chats/chat-id/messages"
    assert (
        request.content == b'{"body":{"contentType":"html","content":"<p>Hello</p>"}}'
    )
