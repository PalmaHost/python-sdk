"""Services / compute instances — /v1/services (full lifecycle)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class ServicesResource(Resource):
    """Provision and manage compute instances and their full lifecycle.

    Power/control verbs (reboot, shutdown, start, reinstall, resize, clone,
    renew) return an accepted/202 acknowledgement or the updated ``Instance``.
    """

    # -- collection ------------------------------------------------------

    def list(
        self,
        *,
        status: Optional[str] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
        group_id: Optional[str] = None,
    ) -> List[JSON]:
        """GET /v1/services?status=&cursor=&limit=&group_id= -> [Instance]"""
        return self._client._request(
            "GET",
            "/services",
            params={
                "status": status,
                "cursor": cursor,
                "limit": limit,
                "group_id": group_id,
            },
        )

    def create(
        self,
        *,
        plan_id: str,
        location_id: str,
        label: str,
        hostname: str,
        os_image: str,
        billing_period: str,
        ssh_key_ids: Optional[List[str]] = None,
        group_id: Optional[str] = None,
        config: Optional[JSON] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/services -> 201 Instance.

        Args:
            plan_id: Plan to provision (NOT ``plan``/``plan_code``).
            location_id: Location to deploy in (NOT ``region``/``location_code``).
            label: Human-readable label.
            hostname: Instance hostname.
            os_image: OS image identifier.
            billing_period: One of hourly/monthly/quarterly/semiannual/annual.
            ssh_key_ids: Optional SSH key IDs to inject.
            group_id: Optional service group to place the instance in.
            config: Optional provider-specific config object.
        """
        body: JSON = {
            "plan_id": plan_id,
            "location_id": location_id,
            "label": label,
            "hostname": hostname,
            "os_image": os_image,
            "billing_period": billing_period,
        }
        if ssh_key_ids is not None:
            body["ssh_key_ids"] = ssh_key_ids
        if group_id is not None:
            body["group_id"] = group_id
        if config is not None:
            body["config"] = config
        return self._client._request(
            "POST", "/services", json=body, idempotency_key=idempotency_key
        )

    # -- single instance (note trailing slash on bare {id}/) ------------

    def get(self, service_id: str) -> JSON:
        """GET /v1/services/{id}/ -> Instance"""
        return self._client._request("GET", f"/services/{service_id}/")

    def rename(
        self, service_id: str, *, label: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """PATCH /v1/services/{id}/ {label} -> Instance"""
        return self._client._request(
            "PATCH",
            f"/services/{service_id}/",
            json={"label": label},
            idempotency_key=idempotency_key,
        )

    def delete(
        self, service_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """DELETE /v1/services/{id}/ -> 202"""
        return self._client._request(
            "DELETE", f"/services/{service_id}/", idempotency_key=idempotency_key
        )

    # -- power -----------------------------------------------------------

    def reboot(
        self, service_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/services/{id}/reboot -> 202 {status:"accepted"}"""
        return self._client._request(
            "POST", f"/services/{service_id}/reboot", idempotency_key=idempotency_key
        )

    def shutdown(
        self, service_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/services/{id}/shutdown -> 202 {status:"accepted"}"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/shutdown",
            idempotency_key=idempotency_key,
        )

    def start(
        self, service_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/services/{id}/start -> 202 {status:"accepted"}"""
        return self._client._request(
            "POST", f"/services/{service_id}/start", idempotency_key=idempotency_key
        )

    # -- lifecycle -------------------------------------------------------

    def reinstall(
        self,
        service_id: str,
        *,
        os_image: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/services/{id}/reinstall {os_image} -> 202 {status:"reinstalling"}"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/reinstall",
            json={"os_image": os_image},
            idempotency_key=idempotency_key,
        )

    def resize(
        self,
        service_id: str,
        *,
        new_plan_id: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/services/{id}/resize {new_plan_id} -> Instance"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/resize",
            json={"new_plan_id": new_plan_id},
            idempotency_key=idempotency_key,
        )

    def clone(
        self, service_id: str, *, label: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/services/{id}/clone {label} -> 201 Instance"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/clone",
            json={"label": label},
            idempotency_key=idempotency_key,
        )

    def renew(
        self, service_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/services/{id}/renew -> Instance"""
        return self._client._request(
            "POST", f"/services/{service_id}/renew", idempotency_key=idempotency_key
        )

    # -- status / credentials / console ---------------------------------

    def status(self, service_id: str) -> JSON:
        """GET /v1/services/{id}/status -> ServerStatus"""
        return self._client._request("GET", f"/services/{service_id}/status")

    def credentials(self, service_id: str) -> JSON:
        """GET /v1/services/{id}/credentials -> {username, password}"""
        return self._client._request("GET", f"/services/{service_id}/credentials")

    def reset_password(
        self, service_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/services/{id}/reset-password -> {password}"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/reset-password",
            idempotency_key=idempotency_key,
        )

    def console(self, service_id: str) -> JSON:
        """GET /v1/services/{id}/console -> {url}"""
        return self._client._request("GET", f"/services/{service_id}/console")

    def console_ticket(
        self, service_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/services/{id}/console/ticket -> {ticket, password, ws_path}"""
        return self._client._request(
            "POST",
            f"/services/{service_id}/console/ticket",
            idempotency_key=idempotency_key,
        )

    def console_ws_url(self, ticket: str) -> str:
        """Build the WebSocket URL for GET /v1/console/ws?ticket=.

        The console websocket uses ticket auth and lives outside the auth
        group; this returns the full ``ws(s)://`` URL to connect to (e.g. via
        ``websockets``/``websocket-client``). The SDK does not open the socket.
        """
        base = self._client.base_url
        if base.startswith("https://"):
            base = "wss://" + base[len("https://"):]
        elif base.startswith("http://"):
            base = "ws://" + base[len("http://"):]
        return f"{base}/console/ws?ticket={ticket}"
