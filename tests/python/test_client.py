# <meta:header>
#   <meta:licence>
#     Copyright (C) 2026 University of Manchester.
#
#     This information is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.
#
#     This information is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.
#
#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <http://www.gnu.org/licenses/>.
#   </meta:licence>
# </meta:header>
#
# AIMetrics: [
#     {
#     "interval": "2026-12-23T16:36:53/2026-12-23T16:50:00",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-v4.1-flash-1017",
#     "contribution": {
#       "value": 100,
#       "units": "%"
#       }
#     }
#   ]
#

import base64
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import UUID

from calycopis_cecrops_client import ApiException
from calycopis_cecrops_client.models import (
    CecropsComputeAllocation,
    CecropsComputeAllocationCreate,
    CecropsComputeMemoryFloorPolicy,
    CecropsComputePolicy,
    CecropsComputePoolCreate,
    CecropsComputePoolUpdate,
    CecropsIdentityCreate,
    CecropsProblemDetails,
    CecropsUpdate,
)
from calycopis_cecrops_client.wrappers import CecropsAdminClient


POOL_UUID = UUID("5b2f5cc8-4f1c-4e4e-9c14-0d4c17c6a2e3")
ALLOCATION_UUID = UUID("8c2a9cc8-52a1-4f0f-a50c-4e0fa93f7d9c")
NOW = "2026-12-23T12:00:00Z"


def pool_payload(priority=0):
    return {
        "uuid": str(POOL_UUID),
        "name": "default",
        "description": "Default compute pool",
        "priority": priority,
        "enabled": True,
        "created": NOW,
    }


def allocation_payload():
    return {
        "uuid": str(ALLOCATION_UUID),
        "pool": str(POOL_UUID),
        "cores": 4,
        "memory": 8,
        "start": NOW,
        "created": NOW,
    }


class TestHandler(BaseHTTPRequestHandler):

    requests = []
    next_priority = 0

    def log_message(self, format, *args):
        pass

    def _record(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        self.requests.append({
            "method": self.command,
            "path": self.path,
            "headers": dict(self.headers.items()),
            "body": body,
            "json": json.loads(body) if body else None,
        })
        return self.requests[-1]

    def _send(self, status, payload=None, extra_headers=None, content_type="application/json"):
        body = b""
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        if payload is not None:
            self.send_header("Content-Type", content_type)
        for name, value in (extra_headers or {}).items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_POST(self):
        request = self._record()
        if self.path == "/admin/pools/compute":
            self._send(201, pool_payload(), {"Location": f"/admin/pools/compute/{POOL_UUID}"})
            return
        if self.path == f"/admin/pools/compute/{POOL_UUID}":
            priority = request["json"].get("priority") or 0
            self._send(200, pool_payload(priority=priority))
            return
        if self.path == f"/admin/pools/compute/{POOL_UUID}/allocations":
            self._send(303, extra_headers={"Location": f"/admin/allocations/compute/{ALLOCATION_UUID}"})
            return
        if self.path == "/admin/identities":
            self._send(
                400,
                {
                    "type": "urn:ivoa:calycopis:error:invalid-identity",
                    "title": "Invalid identity request",
                    "status": 400,
                    "detail": "A username is required.",
                    "instance": "/admin/identities",
                },
                content_type="application/problem+json",
            )
            return
        self._send(404, {"type": "about:blank", "title": "Not Found", "status": 404}, content_type="application/problem+json")

    def do_GET(self):
        self._record()
        if self.path == f"/admin/allocations/compute/{ALLOCATION_UUID}":
            self._send(200, allocation_payload())
            return
        self._send(404, {"type": "about:blank", "title": "Not Found", "status": 404}, content_type="application/problem+json")


class ClientTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), TestHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.host = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def setUp(self):
        TestHandler.requests = []
        self.client = CecropsAdminClient(
            host=self.host,
            username="admin",
            password="secret",
        )

    def test_generated_client_uses_json_and_basic_auth(self):
        pool = self.client.compute_pools.compute_pool_create(
            CecropsComputePoolCreate(name="default", description="Default compute pool")
        )
        self.assertEqual(POOL_UUID, pool.uuid)

        request = TestHandler.requests[-1]
        self.assertEqual("application/json", request["headers"]["Content-Type"])
        expected = base64.b64encode(b"admin:secret").decode("ascii")
        self.assertEqual(f"Basic {expected}", request["headers"]["Authorization"])

    def test_update_body_carries_kind(self):
        update = CecropsComputePoolUpdate(kind="uri:compute-pool-update", priority=7)
        pool = self.client.compute_pools.compute_pool_update(POOL_UUID, update)
        self.assertEqual(7, pool.priority)
        request = TestHandler.requests[-1]
        self.assertEqual("application/json", request["headers"]["Content-Type"])
        self.assertEqual("uri:compute-pool-update", request["json"]["kind"])
        self.assertEqual(7, request["json"]["priority"])

    def test_update_discriminator_decodes_concrete_model(self):
        update = CecropsUpdate.from_dict({
            "kind": "uri:compute-pool-update",
            "priority": 7,
        })
        self.assertIsInstance(update, CecropsComputePoolUpdate)
        self.assertEqual("uri:compute-pool-update", update.kind)

    def test_policy_response_discriminator_decodes_concrete_model(self):
        policy = CecropsComputePolicy.from_dict({
            "uuid": "a5d4c8de-79b4-4fb3-9913-4c0e829b2c9e",
            "pool": str(POOL_UUID),
            "kind": "memory-floor",
            "name": "at-least-eight",
            "minimumMemory": 8,
            "created": NOW,
        })
        self.assertIsInstance(policy, CecropsComputeMemoryFloorPolicy)
        self.assertEqual(8, policy.minimum_memory)

    def test_problem_details_decode_from_client_exception(self):
        with self.assertRaises(ApiException) as caught:
            self.client.admin_identity.admin_identity_create(
                CecropsIdentityCreate(username="existing", password="secret")
            )
        problem = CecropsProblemDetails.from_json(caught.exception.body)
        self.assertEqual("urn:ivoa:calycopis:error:invalid-identity", problem.type)
        self.assertEqual(400, problem.status)
        self.assertEqual("Invalid identity request", problem.title)

    def test_allocation_create_follows_location(self):
        allocation = self.client.create_compute_allocation(
            POOL_UUID,
            CecropsComputeAllocationCreate(cores=4, memory=8),
        )
        self.assertIsInstance(allocation, CecropsComputeAllocation)
        self.assertEqual(ALLOCATION_UUID, allocation.uuid)
        self.assertEqual(4, allocation.cores)
        self.assertEqual("application/json", TestHandler.requests[0]["headers"]["Content-Type"])
        paths = [request["path"] for request in TestHandler.requests]
        self.assertIn(f"/admin/pools/compute/{POOL_UUID}/allocations", paths)
        self.assertIn(f"/admin/allocations/compute/{ALLOCATION_UUID}", paths)


if __name__ == "__main__":
    unittest.main()
