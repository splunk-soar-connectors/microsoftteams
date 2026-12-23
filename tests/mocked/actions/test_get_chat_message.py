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

from src.actions.get_chat_message import (
    GetChatMessageOutput,
    GetChatMessageParams,
    get_chat_message,
)


def test_get_chat_message_reads_requested_message(graph, asset, soar):
    # Graph documents GET /chats/{chat-id}/messages/{message-id}, returning one
    # chatMessage object: https://learn.microsoft.com/en-us/graph/api/chatmessage-get?view=graph-rest-1.0
    response = required_fields_as_null(GetChatMessageOutput)
    response.update(
        {
            "id": "message-id",
            "chatId": "chat-id",
            "createdDateTime": "2030-01-01T10:00:00Z",
            "messageType": "message",
            "body": {"contentType": "text", "content": "Hello"},
        }
    )
    graph.enqueue(response)

    result = get_chat_message(
        GetChatMessageParams(chat_id="chat-id", message_id="message-id"), soar, asset
    )

    assert isinstance(result, GetChatMessageOutput)
    assert graph.requests[0].method == "GET"
    assert graph.requests[0].url.path == "/v1.0/chats/chat-id/messages/message-id"
