"""Support — /v1/support (tickets, knowledge base, shared credentials)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class SupportResource(Resource):
    """Support tickets, the knowledge base, and time-limited shared credentials."""

    # -- tickets ---------------------------------------------------------

    def list_tickets(self) -> List[JSON]:
        """GET /v1/support/tickets -> [Ticket]"""
        return self._client._request("GET", "/support/tickets")

    def create_ticket(
        self,
        *,
        subject: str,
        department: str,
        priority: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/support/tickets {subject,department,priority} -> 201 Ticket"""
        return self._client._request(
            "POST",
            "/support/tickets",
            json={
                "subject": subject,
                "department": department,
                "priority": priority,
            },
            idempotency_key=idempotency_key,
        )

    def get_ticket(self, ticket_id: str) -> JSON:
        """GET /v1/support/tickets/{id} -> {ticket, messages}"""
        return self._client._request("GET", f"/support/tickets/{ticket_id}")

    def add_message(
        self,
        ticket_id: str,
        *,
        body: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/support/tickets/{id}/messages {body} -> 201 TicketMessage"""
        return self._client._request(
            "POST",
            f"/support/tickets/{ticket_id}/messages",
            json={"body": body},
            idempotency_key=idempotency_key,
        )

    def close_ticket(
        self, ticket_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/support/tickets/{id}/close -> Ticket"""
        return self._client._request(
            "POST",
            f"/support/tickets/{ticket_id}/close",
            idempotency_key=idempotency_key,
        )

    # -- knowledge base --------------------------------------------------

    def search_kb(
        self, *, q: Optional[str] = None, locale: Optional[str] = None
    ) -> List[JSON]:
        """GET /v1/support/kb?q=&locale= -> [KBArticle]"""
        return self._client._request(
            "GET", "/support/kb", params={"q": q, "locale": locale}
        )

    # -- shared credentials ---------------------------------------------

    def share_credential(
        self,
        *,
        label: str,
        secret: str,
        ttl_minutes: int,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/support/credentials {label,secret,ttl_minutes} -> 201 SharedCredential"""
        return self._client._request(
            "POST",
            "/support/credentials",
            json={"label": label, "secret": secret, "ttl_minutes": ttl_minutes},
            idempotency_key=idempotency_key,
        )
