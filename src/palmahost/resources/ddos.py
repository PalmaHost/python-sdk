"""DDoS protection — profiles, per-service profile assignment, events."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class DdosResource(Resource):
    """DDoS mitigation profiles and attack events."""

    def list_profiles(self) -> List[JSON]:
        """GET /v1/ddos/profiles -> [DdosProfile]"""
        return self._client._request("GET", "/ddos/profiles")

    def get_service_profile(self, service_id: str) -> JSON:
        """GET /v1/services/{id}/ddos/profile -> {profiles:[code]}"""
        return self._client._request("GET", f"/services/{service_id}/ddos/profile")

    def set_service_profile(
        self,
        service_id: str,
        *,
        profile: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """PUT /v1/services/{id}/ddos/profile {profile} -> {status:"applied"}"""
        return self._client._request(
            "PUT",
            f"/services/{service_id}/ddos/profile",
            json={"profile": profile},
            idempotency_key=idempotency_key,
        )

    def remove_service_profile(
        self,
        service_id: str,
        *,
        profile: str,
        idempotency_key: Optional[str] = None,
    ) -> None:
        """DELETE /v1/services/{id}/ddos/profile {profile} -> 204"""
        return self._client._request(
            "DELETE",
            f"/services/{service_id}/ddos/profile",
            json={"profile": profile},
            idempotency_key=idempotency_key,
        )

    def list_events(self, service_id: str) -> List[JSON]:
        """GET /v1/services/{id}/ddos/events -> [DdosEvent]"""
        return self._client._request("GET", f"/services/{service_id}/ddos/events")
