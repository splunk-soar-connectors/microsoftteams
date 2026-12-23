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

from src.actions.send_channel_message import (
    SendChannelMessageOutput,
    SendChannelMessageParams,
    send_channel_message,
)


def test_send_channel_message_checks_channel_then_posts_html(graph, asset, soar):
    # These routes and the message body shape follow Graph's channel-list and
    # create-message documentation:
    # https://learn.microsoft.com/en-us/graph/api/channel-list?view=graph-rest-1.0
    # https://learn.microsoft.com/en-us/graph/api/channel-post-messages?view=graph-rest-1.0
    graph.enqueue({"value": [{"id": "channel-id"}]})
    response = required_fields_as_null(SendChannelMessageOutput)
    response.update(
        {
            "id": "message-id",
            "createdDateTime": "2030-01-01T10:00:00Z",
            "messageType": "message",
            "body": {"contentType": "html", "content": "Hello"},
        }
    )
    graph.enqueue(response, status_code=201)

    result = send_channel_message(
        SendChannelMessageParams(
            group_id="team-id", channel_id="channel-id", message="Hello"
        ),
        soar,
        asset,
    )

    assert isinstance(result, SendChannelMessageOutput)
    assert [(request.method, request.url.path) for request in graph.requests] == [
        ("GET", "/v1.0/teams/team-id/channels"),
        ("POST", "/v1.0/teams/team-id/channels/channel-id/messages"),
    ]
    assert (
        graph.requests[-1].content
        == b'{"body":{"contentType":"html","content":"Hello"}}'
    )
