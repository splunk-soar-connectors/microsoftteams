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
from datetime import datetime, timedelta

import pytest

from tests.support import required_fields_as_null

from src.actions.create_meeting import (
    CreateMeetingOutput,
    CreateMeetingParams,
    create_meeting,
)


@pytest.mark.parametrize("add_calendar_event", [False, True])
def test_create_meeting_uses_graph_payload_for_selected_mode(
    graph, asset, soar, add_calendar_event
):
    response = required_fields_as_null(CreateMeetingOutput)
    response["id"] = "event-id" if add_calendar_event else "meeting-id"
    response["subject"] = "Planning"
    if add_calendar_event:
        response.update(
            {
                "isOnlineMeeting": True,
                "onlineMeetingProvider": "teamsForBusiness",
            }
        )
    else:
        response.update(
            {
                "startDateTime": "2030-01-01T10:00:00Z",
                "endDateTime": "2030-01-01T11:00:00Z",
                "joinWebUrl": "https://teams.microsoft.com/meet/meeting-id",
            }
        )
    graph.enqueue(response, status_code=201)

    result = create_meeting(
        CreateMeetingParams(
            add_calendar_event=add_calendar_event,
            subject="Planning",
            description="Agenda" if add_calendar_event else None,
            start_time="2030-01-01T10:00:00" if add_calendar_event else None,
            end_time="2030-01-01T11:00:00" if add_calendar_event else None,
            attendees="person@example.test"
            if add_calendar_event
            else "ignored@example.test",
        ),
        soar,
        asset,
    )

    assert isinstance(result, CreateMeetingOutput)
    request = graph.requests[0]
    assert request.method == "POST"
    if add_calendar_event:
        assert request.url.path == "/v1.0/me/calendar/events"
        assert json.loads(request.content) == {
            "subject": "Planning",
            "isOnlineMeeting": True,
            "onlineMeetingProvider": "teamsForBusiness",
            "body": {"contentType": "text", "content": "Agenda"},
            "start": {"dateTime": "2030-01-01T10:00:00", "timeZone": "UTC"},
            "end": {"dateTime": "2030-01-01T11:00:00", "timeZone": "UTC"},
            "attendees": [{"emailAddress": {"address": "person@example.test"}}],
        }
    else:
        assert request.url.path == "/v1.0/me/onlineMeetings"
        payload = json.loads(request.content)
        assert payload["subject"] == "Planning"
        start = datetime.fromisoformat(payload["startDateTime"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(payload["endDateTime"].replace("Z", "+00:00"))
        assert end - start == timedelta(hours=1)
        assert "description" not in payload
        assert "attendees" not in payload


def test_calendar_meeting_requires_start_and_end_times(graph, asset, soar):
    result = create_meeting(
        CreateMeetingParams(
            add_calendar_event=True,
            subject="Planning",
            start_time="2030-01-01T10:00:00",
        ),
        soar,
        asset,
    )

    assert result.get_status() is False
    assert graph.requests == []


def test_create_meeting_defaults_subject_for_standalone_mode(graph, asset, soar):
    response = required_fields_as_null(CreateMeetingOutput)
    response.update(
        {
            "id": "meeting-id",
            "subject": "Microsoft Teams Meeting",
            "startDateTime": "2030-01-01T10:00:00Z",
            "endDateTime": "2030-01-01T11:00:00Z",
        }
    )
    graph.enqueue(response, status_code=201)

    result = create_meeting(CreateMeetingParams(), soar, asset)

    assert isinstance(result, CreateMeetingOutput)
    payload = json.loads(graph.requests[0].content)
    assert payload["subject"] == "Microsoft Teams Meeting"
    start = datetime.fromisoformat(payload["startDateTime"].replace("Z", "+00:00"))
    end = datetime.fromisoformat(payload["endDateTime"].replace("Z", "+00:00"))
    assert end - start == timedelta(hours=1)
