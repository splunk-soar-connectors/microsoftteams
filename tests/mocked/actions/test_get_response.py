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

from src.actions.get_response import (
    GetResponseMessageOutput,
    GetResponseMessageParams,
    get_response,
)


def test_get_response_finds_documented_quote_reply(graph, asset, soar):
    # Graph quote replies use a messageReference attachment whose ID identifies
    # the referenced chat message:
    # https://learn.microsoft.com/en-us/graph/teams-messaging-overview
    # https://learn.microsoft.com/en-us/graph/api/chatmessage-replywithquote?view=graph-rest-1.0
    # The collection request supports the documented order and page size:
    # https://learn.microsoft.com/en-us/graph/api/chat-list-messages?view=graph-rest-1.0
    graph.enqueue(
        {
            "value": [
                {"id": "parent-message", "attachments": []},
                {
                    "id": "reply-message",
                    "attachments": [
                        {
                            "id": "parent-message",
                            "contentType": "messageReference",
                            "content": json.dumps(
                                {
                                    "messageId": "parent-message",
                                    "messagePreview": "Original message",
                                }
                            ),
                        }
                    ],
                    "body": {
                        "contentType": "html",
                        "content": (
                            '<p></p>\n<attachment id="parent-message"></attachment>'
                            "\nThanks\n<p></p>"
                        ),
                    },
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
    assert result[0].body.message_reply == "Thanks"
    assert graph.requests[0].method == "GET"
    assert graph.requests[0].url.path == "/v1.0/chats/chat-id/messages"
    assert graph.requests[0].url.params["$top"] == "50"
