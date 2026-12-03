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

import pytest

from tests.support import required_fields_as_null

from src.actions.create_meeting import (
    CreateMeetingOutput,
    CreateMeetingParams,
    create_meeting,
)


@pytest.mark.parametrize(
    ("add_calendar_event", "expected_path", "expected_body"),
    [
        (False, "/me/onlineMeetings", {"subject": "Planning"}),
        (
            True,
            "/me/calendar/events",
            {
                "subject": "Planning",
                "isOnlineMeeting": True,
                "body": {"content": "Agenda"},
                "start": {"dateTime": "2030-01-01T10:00:00", "timeZone": "UTC"},
                "end": {"dateTime": "2030-01-01T10:30:00", "timeZone": "UTC"},
                "attendees": [{"emailAddress": {"address": "person@example.test"}}],
            },
        ),
    ],
)
def test_create_meeting_selects_graph_route_and_payload(
    graph, asset, soar, add_calendar_event, expected_path, expected_body
):
    # These are the documented Graph routes. The calendar case follows the
    # event example; the online-meeting docs show startDateTime/endDateTime too.
    # Its simplified 201 fixture checks connector response parsing only and
    # does not claim Graph accepts the subject-only request currently sent.
    # https://learn.microsoft.com/en-us/graph/api/application-post-onlinemeetings?view=graph-rest-1.0
    # https://learn.microsoft.com/en-us/graph/api/calendar-post-events?view=graph-rest-1.0
    graph.enqueue(required_fields_as_null(CreateMeetingOutput))

    params = CreateMeetingParams(
        add_calendar_event=add_calendar_event,
        subject="Planning",
        description="Agenda" if add_calendar_event else None,
        start_time="2030-01-01T10:00:00" if add_calendar_event else None,
        end_time="2030-01-01T10:30:00" if add_calendar_event else None,
        attendees="person@example.test" if add_calendar_event else None,
    )
    result = create_meeting(params, soar, asset)

    assert isinstance(result, CreateMeetingOutput)
    request = graph.requests[0]
    assert request.method == "POST"
    assert request.url.path == "/v1.0" + expected_path
    assert json.loads(request.content) == expected_body
