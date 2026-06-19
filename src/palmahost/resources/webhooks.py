"""Webhook endpoints — /v1/webhooks."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class WebhooksResource(Resource):
    """Outbound webhook endpoints, their deliveries, and test sends."""

    def list(self) -> List[JSON]:
        """GET /v1/webhooks -> [Endpoint]"""
        return self._client._request("GET", "/webhooks")

    def create(
        self,
        *,
        url: str,
        events: List[str],
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/webhooks {url,events} -> 201 Endpoint"""
        return self._client._request(
            "POST",
            "/webhooks",
            json={"url": url, "events": events},
            idempotency_key=idempotency_key,
        )

    def delete(
        self, webhook_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/webhooks/{id} -> 204"""
        return self._client._request(
            "DELETE", f"/webhooks/{webhook_id}", idempotency_key=idempotency_key
        )

    def list_deliveries(self, webhook_id: str) -> List[JSON]:
        """GET /v1/webhooks/{id}/deliveries -> [Delivery]"""
        return self._client._request("GET", f"/webhooks/{webhook_id}/deliveries")

    def test(
        self, webhook_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/webhooks/{id}/test -> 202 {status:"sent"}"""
        return self._client._request(
            "POST",
            f"/webhooks/{webhook_id}/test",
            idempotency_key=idempotency_key,
        )
