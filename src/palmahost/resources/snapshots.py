"""Snapshots & backups — /v1/services/{id}/snapshots, /v1/snapshots, backups."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class SnapshotsResource(Resource):
    """Point-in-time snapshots and scheduled backups for an instance."""

    # -- snapshots -------------------------------------------------------

    def list(self, service_id: str) -> List[JSON]:
        """GET /v1/services/{id}/snapshots/ -> [Snapshot]"""
        return self._client._request("GET", f"/services/{service_id}/snapshots/")

    def create(
        self,
        service_id: str,
        *,
        name: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/services/{id}/snapshots/ {name} -> 201 Snapshot"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/snapshots/",
            json={"name": name},
            idempotency_key=idempotency_key,
        )

    def restore(
        self, snapshot_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/snapshots/{id}/restore -> 202 {status:"restoring"}"""
        return self._client._request(
            "POST",
            f"/snapshots/{snapshot_id}/restore",
            idempotency_key=idempotency_key,
        )

    def delete(
        self, snapshot_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/snapshots/{id}/ -> 204"""
        return self._client._request(
            "DELETE", f"/snapshots/{snapshot_id}/", idempotency_key=idempotency_key
        )

    # -- backups ---------------------------------------------------------

    def list_backups(self, service_id: str) -> List[JSON]:
        """GET /v1/services/{id}/backups/ -> [Backup]"""
        return self._client._request("GET", f"/services/{service_id}/backups/")

    def create_backup(
        self,
        service_id: str,
        *,
        schedule: str,
        retention: int,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/services/{id}/backups/ {schedule,retention} -> 201 Backup"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/backups/",
            json={"schedule": schedule, "retention": retention},
            idempotency_key=idempotency_key,
        )
