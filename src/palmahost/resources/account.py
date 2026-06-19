"""Account, team, IP allowlist and service groups — /v1/account."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class AccountResource(Resource):
    """The authenticated account profile, team members, IP allowlist, groups."""

    # -- profile ---------------------------------------------------------

    def get(self) -> JSON:
        """GET /v1/account -> AccountProfile"""
        return self._client._request("GET", "/account")

    def update(
        self,
        *,
        name: Optional[str] = None,
        company_name: Optional[str] = None,
        tax_id: Optional[str] = None,
        billing_address: Optional[JSON] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """PATCH /v1/account -> AccountProfile"""
        body: JSON = {}
        if name is not None:
            body["name"] = name
        if company_name is not None:
            body["company_name"] = company_name
        if tax_id is not None:
            body["tax_id"] = tax_id
        if billing_address is not None:
            body["billing_address"] = billing_address
        return self._client._request(
            "PATCH", "/account", json=body, idempotency_key=idempotency_key
        )

    def set_preferences(
        self,
        *,
        language: str,
        currency: str,
        notification_channels: List[str],
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """PUT /v1/account/preferences"""
        return self._client._request(
            "PUT",
            "/account/preferences",
            json={
                "language": language,
                "currency": currency,
                "notification_channels": notification_channels,
            },
            idempotency_key=idempotency_key,
        )

    def set_support_pin(
        self, *, pin: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """PUT /v1/account/support-pin"""
        return self._client._request(
            "PUT",
            "/account/support-pin",
            json={"pin": pin},
            idempotency_key=idempotency_key,
        )

    # -- team ------------------------------------------------------------

    def list_team(self) -> List[JSON]:
        """GET /v1/account/team/"""
        return self._client._request("GET", "/account/team/")

    def add_team_member(
        self,
        *,
        email: str,
        permissions: List[str],
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/account/team/ -> TeamMember"""
        return self._client._request(
            "POST",
            "/account/team/",
            json={"email": email, "permissions": permissions},
            idempotency_key=idempotency_key,
        )

    def remove_team_member(
        self, user_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/account/team/{userID} -> 204"""
        return self._client._request(
            "DELETE", f"/account/team/{user_id}", idempotency_key=idempotency_key
        )

    # -- IP allowlist ----------------------------------------------------

    def get_ip_allowlist(self) -> List[str]:
        """GET /v1/account/ip-allowlist/ -> [CIDR]"""
        return self._client._request("GET", "/account/ip-allowlist/")

    def set_ip_allowlist(
        self, *, cidrs: List[str], idempotency_key: Optional[str] = None
    ) -> List[str]:
        """PUT /v1/account/ip-allowlist/ -> [CIDR]"""
        return self._client._request(
            "PUT",
            "/account/ip-allowlist/",
            json={"cidrs": cidrs},
            idempotency_key=idempotency_key,
        )

    # -- service groups --------------------------------------------------

    def list_groups(self) -> List[JSON]:
        """GET /v1/account/groups/"""
        return self._client._request("GET", "/account/groups/")

    def create_group(
        self, *, name: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/account/groups/ -> ServiceGroup"""
        return self._client._request(
            "POST",
            "/account/groups/",
            json={"name": name},
            idempotency_key=idempotency_key,
        )

    def delete_group(
        self, group_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/account/groups/{id} -> 204"""
        return self._client._request(
            "DELETE", f"/account/groups/{group_id}", idempotency_key=idempotency_key
        )
