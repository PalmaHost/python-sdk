"""Billing — /v1/billing (balance, transactions, top-up, invoices, auto-topup,
gift cards) plus promotion validation."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class BillingResource(Resource):
    """Account balance, ledger, top-ups, invoices, auto-topup and gift cards."""

    def balance(self) -> JSON:
        """GET /v1/billing/balance -> Money{cents, currency}"""
        return self._client._request("GET", "/billing/balance")

    def list_transactions(
        self,
        *,
        type: Optional[str] = None,
        cursor: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[JSON]:
        """GET /v1/billing/transactions?type=&cursor=&limit="""
        return self._client._request(
            "GET",
            "/billing/transactions",
            params={"type": type, "cursor": cursor, "limit": limit},
        )

    def topup(
        self,
        *,
        amount_cents: int,
        provider: str,
        currency: str,
        withdrawal_waived: bool,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/billing/topup -> {payment_id, redirect_url}"""
        return self._client._request(
            "POST",
            "/billing/topup",
            json={
                "amount_cents": amount_cents,
                "provider": provider,
                "currency": currency,
                "withdrawal_waived": withdrawal_waived,
            },
            idempotency_key=idempotency_key,
        )

    # -- invoices --------------------------------------------------------

    def list_invoices(self) -> List[JSON]:
        """GET /v1/billing/invoices"""
        return self._client._request("GET", "/billing/invoices")

    def invoice_pdf(self, invoice_id: str) -> bytes:
        """GET /v1/billing/invoices/{id}/pdf -> raw application/pdf bytes"""
        return self._client._request_raw(
            "GET", f"/billing/invoices/{invoice_id}/pdf"
        )

    # -- auto top-up -----------------------------------------------------

    def get_auto_topup(self) -> JSON:
        """GET /v1/billing/auto-topup -> AutoTopup"""
        return self._client._request("GET", "/billing/auto-topup")

    def set_auto_topup(
        self,
        *,
        enabled: bool,
        threshold_cents: int,
        amount_cents: int,
        method_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """PUT /v1/billing/auto-topup -> AutoTopup"""
        body: JSON = {
            "enabled": enabled,
            "threshold_cents": threshold_cents,
            "amount_cents": amount_cents,
        }
        if method_id is not None:
            body["method_id"] = method_id
        return self._client._request(
            "PUT", "/billing/auto-topup", json=body, idempotency_key=idempotency_key
        )

    # -- gift cards ------------------------------------------------------

    def redeem_gift_card(
        self, *, code: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/billing/gift-cards/redeem -> GiftCard"""
        return self._client._request(
            "POST",
            "/billing/gift-cards/redeem",
            json={"code": code},
            idempotency_key=idempotency_key,
        )

    # -- promotions ------------------------------------------------------

    def validate_promotion(
        self, *, code: str, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/promotions/validate -> Promotion"""
        return self._client._request(
            "POST",
            "/promotions/validate",
            json={"code": code},
            idempotency_key=idempotency_key,
        )
