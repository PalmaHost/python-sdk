"""Affiliate program — /v1/affiliate."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class AffiliateResource(Resource):
    """Affiliate enrollment, tracking (clicks/signups/conversions) and payouts."""

    def get(self) -> JSON:
        """GET /v1/affiliate -> Affiliate"""
        return self._client._request("GET", "/affiliate")

    def enroll(self, *, idempotency_key: Optional[str] = None) -> JSON:
        """POST /v1/affiliate/enroll -> 201 Affiliate"""
        return self._client._request(
            "POST", "/affiliate/enroll", idempotency_key=idempotency_key
        )

    def track_click(
        self, *, code: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/affiliate/clicks {code} -> {status:"ok"}"""
        return self._client._request(
            "POST",
            "/affiliate/clicks",
            json={"code": code},
            idempotency_key=idempotency_key,
        )

    def track_signup(
        self, *, code: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/affiliate/signups {code} -> {status:"ok"}"""
        return self._client._request(
            "POST",
            "/affiliate/signups",
            json={"code": code},
            idempotency_key=idempotency_key,
        )

    def track_conversion(
        self,
        *,
        code: str,
        amount_cents: int,
        currency: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/affiliate/conversions {code,amount_cents,currency} -> {status:"ok"}"""
        return self._client._request(
            "POST",
            "/affiliate/conversions",
            json={"code": code, "amount_cents": amount_cents, "currency": currency},
            idempotency_key=idempotency_key,
        )

    def list_payouts(self) -> List[JSON]:
        """GET /v1/affiliate/payouts -> [AffiliatePayout]"""
        return self._client._request("GET", "/affiliate/payouts")

    def request_payout(self, *, idempotency_key: Optional[str] = None) -> JSON:
        """POST /v1/affiliate/payouts -> 201 AffiliatePayout"""
        return self._client._request(
            "POST", "/affiliate/payouts", idempotency_key=idempotency_key
        )
