"""SSH keys — /v1/ssh-keys and per-service attach/detach."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class SSHKeysResource(Resource):
    """Account SSH keys and their attachment to instances."""

    def list(self) -> List[JSON]:
        """GET /v1/ssh-keys/ -> [Key]"""
        return self._client._request("GET", "/ssh-keys/")

    def create(
        self,
        *,
        name: str,
        public_key: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/ssh-keys/ {name,public_key} -> 201 Key"""
        return self._client._request(
            "POST",
            "/ssh-keys/",
            json={"name": name, "public_key": public_key},
            idempotency_key=idempotency_key,
        )

    def delete(self, key_id: str, *, idempotency_key: Optional[str] = None) -> None:
        """DELETE /v1/ssh-keys/{id} -> 204"""
        return self._client._request(
            "DELETE", f"/ssh-keys/{key_id}", idempotency_key=idempotency_key
        )

    def attach(
        self,
        service_id: str,
        key_id: str,
        *,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """PUT /v1/services/{id}/ssh-keys/{keyID}/ -> {status:"attached"}"""
        return self._client._request(
            "PUT",
            f"/services/{service_id}/ssh-keys/{key_id}/",
            idempotency_key=idempotency_key,
        )

    def detach(
        self,
        service_id: str,
        key_id: str,
        *,
        idempotency_key: Optional[str] = None,
    ) -> None:
        """DELETE /v1/services/{id}/ssh-keys/{keyID}/ -> 204"""
        return self._client._request(
            "DELETE",
            f"/services/{service_id}/ssh-keys/{key_id}/",
            idempotency_key=idempotency_key,
        )
