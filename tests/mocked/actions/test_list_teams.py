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
from soar_sdk.params import Params

from src.actions.list_teams import ListTeamsOutput, list_teams


def test_list_teams_filters_groups_to_team_resources(graph, asset, soar):
    # Graph's group resource defines resourceProvisioningOptions and Team;
    # this connector uses the documented group collection/filter shape on beta:
    # https://learn.microsoft.com/en-us/graph/api/group-list?view=graph-rest-beta
    # https://learn.microsoft.com/en-us/graph/api/resources/group?view=graph-rest-1.0
    graph.enqueue(
        {
            "value": [
                {
                    "id": "team-id",
                    "displayName": "Test Team",
                    "resourceProvisioningOptions": ["Team"],
                }
            ]
        }
    )

    result = list_teams(Params(), soar, asset)

    assert len(result) == 1
    assert isinstance(result[0], ListTeamsOutput)
    assert result[0].displayName == "Test Team"
    request = graph.requests[0]
    assert request.method == "GET"
    assert request.url.path == "/beta/groups"
    assert (
        request.url.params["$filter"]
        == "resourceProvisioningOptions/Any(x:x eq 'Team')"
    )
