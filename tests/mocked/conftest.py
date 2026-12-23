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
import httpx2
import pytest

from tests.support import SoarRecorder, create_asset


class GraphResponses:
    def __init__(self):
        self.requests = []
        self.responses = []

    def enqueue(self, payload, status_code=200):
        self.responses.append((status_code, payload))

    def __call__(self, request):
        assert request.url.host == "graph.microsoft.com", (
            "Unexpected request outside Microsoft Graph: " + str(request.url)
        )
        self.requests.append(request)
        if not self.responses:
            raise AssertionError(
                f"Unexpected Graph request: {request.method} {request.url}"
            )
        status_code, payload = self.responses.pop(0)
        return httpx2.Response(status_code, json=payload)


@pytest.fixture
def graph(monkeypatch):
    responses = GraphResponses()
    real_client = httpx2.Client

    def client_with_graph_transport(*args, **kwargs):
        kwargs["transport"] = httpx2.MockTransport(responses)
        return real_client(*args, **kwargs)

    # HTTPX2 MockTransport reference: https://pydantic.dev/docs/httpx2/advanced/transports/#mock-transports
    # Keep the real HTTPX client and SDK auth path. Only the network transport
    # is replaced; the handler rejects all hosts except Microsoft Graph.
    monkeypatch.setattr(httpx2, "Client", client_with_graph_transport)
    return responses


@pytest.fixture
def asset():
    return create_asset()


@pytest.fixture
def soar():
    return SoarRecorder()
