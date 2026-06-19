"""Catalog endpoints (public): products, plans, locations."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class CatalogResource(Resource):
    """Public catalog of products, plans and locations."""

    def list_products(self) -> List[JSON]:
        """GET /v1/products"""
        return self._client._request("GET", "/products")

    def list_plans(self, *, product_id: Optional[str] = None) -> List[JSON]:
        """GET /v1/plans?product_id="""
        return self._client._request(
            "GET", "/plans", params={"product_id": product_id}
        )

    def list_locations(self) -> List[JSON]:
        """GET /v1/locations"""
        return self._client._request("GET", "/locations")

    def location_latency(self, location_id: str) -> JSON:
        """GET /v1/locations/{id}/latency"""
        return self._client._request("GET", f"/locations/{location_id}/latency")

    def ping(self) -> JSON:
        """GET /v1/ping"""
        return self._client._request("GET", "/ping")
