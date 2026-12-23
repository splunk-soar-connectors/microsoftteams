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

from src.actions.get_channel_message import (
    GetChannelMessageOutput,
    GetChannelMessageParams,
    get_channel_message,
)


def test_get_channel_message_checks_channel_then_reads_message(graph, asset, soar):
    # The preflight uses the documented channel collection, then reads one
    # message using the channel route documented here:
    # https://learn.microsoft.com/en-us/graph/api/channel-list?view=graph-rest-1.0
    # https://learn.microsoft.com/en-us/graph/api/chatmessage-get?view=graph-rest-1.0
    graph.enqueue({"value": [{"id": "channel-id"}]})
    response = required_fields_as_null(GetChannelMessageOutput)
    response.update(
        {
            "id": "message-id",
            "createdDateTime": "2030-01-01T10:00:00Z",
            "messageType": "message",
            "body": {"contentType": "text", "content": "Hello"},
            "channelIdentity": {"teamId": "team-id", "channelId": "channel-id"},
        }
    )
    graph.enqueue(response)

    result = get_channel_message(
        GetChannelMessageParams(
            group_id="team-id", channel_id="channel-id", message_id="message-id"
        ),
        soar,
        asset,
    )

    assert isinstance(result, GetChannelMessageOutput)
    assert [(request.method, request.url.path) for request in graph.requests] == [
        ("GET", "/v1.0/teams/team-id/channels"),
        (
            "GET",
            "/v1.0/teams/team-id/channels/channel-id/messages/message-id",
        ),
    ]
