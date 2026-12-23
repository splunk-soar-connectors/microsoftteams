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
from src.actions.list_channels import (
    ListChannelsOutput,
    ListChannelsParams,
    list_channels,
)


def test_list_channels_sends_get_to_team_channels(graph, asset, soar):
    # Graph documents GET /teams/{team-id}/channels with a value collection:
    # https://learn.microsoft.com/en-us/graph/api/channel-list?view=graph-rest-1.0
    graph.enqueue({"value": [{"id": "channel-id"}]})

    result = list_channels(ListChannelsParams(group_id="team-id"), soar, asset)

    assert len(result) == 1
    assert isinstance(result[0], ListChannelsOutput)
    assert graph.requests[0].method == "GET"
    assert str(graph.requests[0].url) == (
        "https://graph.microsoft.com/v1.0/teams/team-id/channels"
    )
