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

from src.actions.list_groups import ListGroupsOutput, list_groups


def test_list_groups_sends_get_to_groups(graph, asset, soar):
    # Graph documents GET /groups and a value collection of group objects:
    # https://learn.microsoft.com/en-us/graph/api/group-list?view=graph-rest-1.0
    graph.enqueue({"value": [{"id": "group-id", "displayName": "Test Group"}]})

    result = list_groups(Params(), soar, asset)

    assert len(result) == 1
    assert isinstance(result[0], ListGroupsOutput)
    assert result[0].displayName == "Test Group"
    assert graph.requests[0].method == "GET"
    assert graph.requests[0].url.path == "/v1.0/groups"
