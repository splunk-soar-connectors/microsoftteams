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
from src.actions.get_response import (
    GetResponseMessageOutput,
    GetResponseMessageParams,
    get_response,
)


def test_get_response_follows_reply_attachment_reference(graph, asset, soar):
    # Graph documents the chat message collection and $top/$orderby request;
    # the attachment-id matching below is the connector's legacy rule, not a
    # Graph-documented parent/reply relationship:
    # https://learn.microsoft.com/en-us/graph/api/chat-list-messages?view=graph-rest-1.0
    # Graph represents actual thread parentage with replyToId (channel messages):
    # https://learn.microsoft.com/en-us/graph/api/resources/chatmessage?view=graph-rest-1.0
    graph.enqueue(
        {
            "value": [
                {"id": "parent-message", "attachments": []},
                {
                    "id": "reply-message",
                    "attachments": [{"id": "parent-message"}],
                    "body": {"content": "<attachment>\nThanks\n<p>"},
                },
            ]
        }
    )

    result = get_response(
        GetResponseMessageParams(chat_id="chat-id", message_id="parent-message"),
        soar,
        asset,
    )

    assert len(result) == 1
    assert isinstance(result[0], GetResponseMessageOutput)
    assert graph.requests[0].method == "GET"
    assert graph.requests[0].url.path == "/v1.0/chats/chat-id/messages"
    assert graph.requests[0].url.params["$top"] == "50"
