"""API token management — /v1/tokens (session-only)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class TokensResource(Resource):
    """Create, list and revoke account-scoped API tokens.

    Note: API tokens can never manage tokens; these endpoints require a
    browser/staff session.
    """

    def list(self) -> List[JSON]:
        """GET /v1/tokens"""
        return self._client._request("GET", "/tokens")

    def create(
        self,
        *,
        name: str,
        scopes: List[str],
        ip_allowlist: Optional[List[str]] = None,
        rate_limit_rpm: Optional[int] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/tokens -> {token, secret}"""
        body: JSON = {"name": name, "scopes": scopes}
        if ip_allowlist is not None:
            body["ip_allowlist"] = ip_allowlist
        if rate_limit_rpm is not None:
            body["rate_limit_rpm"] = rate_limit_rpm
        return self._client._request(
            "POST", "/tokens", json=body, idempotency_key=idempotency_key
        )

    def delete(self, token_id: str, *, idempotency_key: Optional[str] = None) -> None:
        """DELETE /v1/tokens/{id} -> 204"""
        return self._client._request(
            "DELETE", f"/tokens/{token_id}", idempotency_key=idempotency_key
        )
