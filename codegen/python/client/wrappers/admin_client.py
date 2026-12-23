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

"""Small convenience layer over the generated JSON client.

The generated client follows the Calycopis-openapi transport pattern and uses
JSON for every request. This wrapper adds authentication headers and helpers
for allocation creation, whose 303 response does not fit the generated
return-type mapping.
"""

from __future__ import annotations

import base64
from typing import Optional
from urllib.parse import urlparse
from uuid import UUID

from calycopis_cecrops_client import ApiClient, ApiException, Configuration
from calycopis_cecrops_client.api import (
    AdminIdentityApi,
    ComputeAllocationsApi,
    ComputePoliciesApi,
    ComputePoolsApi,
    StorageAllocationsApi,
    StoragePoliciesApi,
    StoragePoolsApi,
)
from calycopis_cecrops_client.models import (
    CecropsComputeAllocation,
    CecropsComputeAllocationCreate,
    CecropsStorageAllocation,
    CecropsStorageAllocationCreate,
)


class CecropsAdminClient:
    """Authenticated access to the generated Calycopis admin API classes."""

    def __init__(
        self,
        host: str = "http://localhost:8080",
        api_client: Optional[ApiClient] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        bearer_token: Optional[str] = None,
    ) -> None:
        if api_client is None:
            api_client = ApiClient(Configuration(host=host))

        if username is not None or password is not None:
            if username is None or password is None:
                raise ValueError("Basic authentication needs both username and password")
            token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
            api_client.set_default_header("Authorization", f"Basic {token}")
        elif bearer_token is not None:
            api_client.set_default_header("Authorization", f"Bearer {bearer_token}")

        self.api_client = api_client
        self.admin_identity = AdminIdentityApi(api_client)
        self.compute_pools = ComputePoolsApi(api_client)
        self.compute_allocations = ComputeAllocationsApi(api_client)
        self.compute_policies = ComputePoliciesApi(api_client)
        self.storage_pools = StoragePoolsApi(api_client)
        self.storage_allocations = StorageAllocationsApi(api_client)
        self.storage_policies = StoragePoliciesApi(api_client)

    @staticmethod
    def _location_uuid(location: str) -> UUID:
        path = urlparse(location).path.rstrip("/")
        return UUID(path.rsplit("/", 1)[-1])

    @staticmethod
    def _raise_for_failure(response, body: bytes) -> None:
        raise ApiException.from_response(
            http_resp=response,
            body=body.decode("utf-8", errors="replace"),
            data=None,
        )

    def _allocation_result(self, response, model_type):
        body = response.read()
        if response.status == 303:
            location = response.headers.get("Location")
            if not location:
                raise RuntimeError("Allocation create returned 303 without a Location header")
            return self._location_uuid(location)
        if 200 <= response.status < 300:
            if body:
                return model_type.from_json(body.decode("utf-8"))
            return None
        self._raise_for_failure(response, body)

    def create_compute_allocation(
        self,
        pool_uuid: UUID,
        allocation: CecropsComputeAllocationCreate,
    ) -> Optional[CecropsComputeAllocation]:
        """Create a compute allocation and return the created allocation."""
        response = self.compute_allocations.compute_pool_allocation_create_without_preload_content(
            pool_uuid, allocation
        )
        result = self._allocation_result(response, CecropsComputeAllocation)
        if isinstance(result, UUID):
            return self.compute_allocations.compute_allocation_select(result)
        return result

    def create_storage_allocation(
        self,
        pool_uuid: UUID,
        allocation: CecropsStorageAllocationCreate,
    ) -> Optional[CecropsStorageAllocation]:
        """Create a storage allocation and return the created allocation."""
        response = self.storage_allocations.storage_pool_allocation_create_without_preload_content(
            pool_uuid, allocation
        )
        result = self._allocation_result(response, CecropsStorageAllocation)
        if isinstance(result, UUID):
            return self.storage_allocations.storage_allocation_select(result)
        return result
