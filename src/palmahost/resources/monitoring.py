"""Monitoring — per-service metrics and account alerts."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class MonitoringResource(Resource):
    """Time-series metrics for instances and threshold-based cloud alerts."""

    # -- metrics ---------------------------------------------------------

    def metrics(
        self,
        service_id: str,
        *,
        from_: Optional[str] = None,
        to: Optional[str] = None,
    ) -> List[JSON]:
        """GET /v1/services/{id}/metrics/?from=&to= -> [MetricPoint].

        ``from_`` maps to the ``from`` query parameter (``from`` is reserved).
        """
        return self._client._request(
            "GET",
            f"/services/{service_id}/metrics/",
            params={"from": from_, "to": to},
        )

    def metrics_stream_url(self, service_id: str) -> str:
        """Full URL for GET /v1/services/{id}/metrics/stream (Server-Sent Events).

        Returns the URL to open an SSE stream against (e.g. with
        ``httpx``'s streaming API or ``sseclient``). The SDK does not consume
        the stream for you.
        """
        return f"{self._client.base_url}/services/{service_id}/metrics/stream"

    # -- alerts ----------------------------------------------------------

    def list_alerts(self) -> List[JSON]:
        """GET /v1/alerts/ -> [CloudAlert]"""
        return self._client._request("GET", "/alerts/")

    def create_alert(
        self, alert: JSON, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/alerts/ CloudAlert -> 201 CloudAlert.

        ``alert`` is a CloudAlert body: name, metric, operator, threshold,
        duration_seconds, cooldown_seconds, target_type, action, channel, and
        optional description/service_id.
        """
        return self._client._request(
            "POST", "/alerts/", json=alert, idempotency_key=idempotency_key
        )

    def update_alert(
        self, alert_id: str, alert: JSON, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """PUT /v1/alerts/{id} CloudAlert -> CloudAlert"""
        return self._client._request(
            "PUT", f"/alerts/{alert_id}", json=alert, idempotency_key=idempotency_key
        )

    def delete_alert(
        self, alert_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/alerts/{id} -> 204"""
        return self._client._request(
            "DELETE", f"/alerts/{alert_id}", idempotency_key=idempotency_key
        )
