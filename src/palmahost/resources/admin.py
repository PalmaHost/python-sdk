"""Admin / staff — /v1/admin (auth, staff, core ops, support queue, fleet).

All endpoints here require a staff session plus the relevant staff permission
(noted in each docstring). Grouped into sub-namespaces:

    client.admin.auth      -> /v1/admin/auth
    client.admin.staff     -> /v1/admin/staff
    client.admin.tickets   -> /v1/admin/tickets (support queue)
    client.admin.fleet     -> /v1/admin clusters/nodes
    client.admin.*         -> /v1/admin core ops (products, accounts, ...)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class AdminAuthResource(Resource):
    """Staff authentication and account impersonation — /v1/admin/auth."""

    def login(self, *, email: str, password: str, totp_code: str) -> JSON:
        """POST /v1/admin/auth/login -> {access_token, session_id}"""
        return self._client._request(
            "POST",
            "/admin/auth/login",
            json={"email": email, "password": password, "totp_code": totp_code},
        )

    def refresh(self) -> JSON:
        """POST /v1/admin/auth/refresh -> {access_token, session_id}"""
        return self._client._request("POST", "/admin/auth/refresh")

    def logout(self, *, session_id: Optional[str] = None) -> JSON:
        """POST /v1/admin/auth/logout -> {status:"ok"}"""
        body: JSON = {}
        if session_id is not None:
            body["session_id"] = session_id
        return self._client._request("POST", "/admin/auth/logout", json=body)

    def totp_enroll(self) -> JSON:
        """POST /v1/admin/auth/totp/enroll -> {secret, provisioning_uri}"""
        return self._client._request("POST", "/admin/auth/totp/enroll")

    def totp_confirm(self, *, code: str) -> JSON:
        """POST /v1/admin/auth/totp/confirm {code} -> {status:"confirmed"}"""
        return self._client._request(
            "POST", "/admin/auth/totp/confirm", json={"code": code}
        )

    def impersonate(
        self, account_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/auth/impersonate/{accountID} -> {access_token}"""
        return self._client._request(
            "POST",
            f"/admin/auth/impersonate/{account_id}",
            idempotency_key=idempotency_key,
        )


class AdminStaffResource(Resource):
    """Staff member management — /v1/admin/staff (staff:write)."""

    def list(self) -> List[JSON]:
        """GET /v1/admin/staff -> [StaffMember]"""
        return self._client._request("GET", "/admin/staff")

    def create(
        self,
        *,
        email: str,
        password: str,
        name: str,
        role: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/staff {email,password,name,role} -> 201 StaffMember"""
        return self._client._request(
            "POST",
            "/admin/staff",
            json={"email": email, "password": password, "name": name, "role": role},
            idempotency_key=idempotency_key,
        )


class AdminTicketsResource(Resource):
    """Support queue (cross-account) — /v1/admin/tickets (tickets:write)."""

    def list(
        self, *, status: Optional[str] = None, limit: Optional[int] = None
    ) -> List[JSON]:
        """GET /v1/admin/tickets?status=&limit= -> [Ticket]"""
        return self._client._request(
            "GET", "/admin/tickets", params={"status": status, "limit": limit}
        )

    def get(self, ticket_id: str) -> JSON:
        """GET /v1/admin/tickets/{id} -> {ticket, messages}"""
        return self._client._request("GET", f"/admin/tickets/{ticket_id}")

    def update(
        self,
        ticket_id: str,
        *,
        subject: Optional[str] = None,
        priority: Optional[str] = None,
        department: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """PATCH /v1/admin/tickets/{id} {subject,priority,department} -> Ticket"""
        body: JSON = {}
        if subject is not None:
            body["subject"] = subject
        if priority is not None:
            body["priority"] = priority
        if department is not None:
            body["department"] = department
        return self._client._request(
            "PATCH",
            f"/admin/tickets/{ticket_id}",
            json=body,
            idempotency_key=idempotency_key,
        )

    def reply(
        self,
        ticket_id: str,
        *,
        body: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/tickets/{id}/reply {body} -> 201 TicketMessage"""
        return self._client._request(
            "POST",
            f"/admin/tickets/{ticket_id}/reply",
            json={"body": body},
            idempotency_key=idempotency_key,
        )

    def note(
        self,
        ticket_id: str,
        *,
        body: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/tickets/{id}/note {body} -> 201 TicketMessage (internal)"""
        return self._client._request(
            "POST",
            f"/admin/tickets/{ticket_id}/note",
            json={"body": body},
            idempotency_key=idempotency_key,
        )

    def assign(
        self,
        ticket_id: str,
        *,
        staff_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/tickets/{id}/assign {staff_id?} -> Ticket"""
        body: JSON = {}
        if staff_id is not None:
            body["staff_id"] = staff_id
        return self._client._request(
            "POST",
            f"/admin/tickets/{ticket_id}/assign",
            json=body,
            idempotency_key=idempotency_key,
        )

    def add_assignee(
        self,
        ticket_id: str,
        *,
        staff_id: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/tickets/{id}/assignees {staff_id} -> Ticket"""
        return self._client._request(
            "POST",
            f"/admin/tickets/{ticket_id}/assignees",
            json={"staff_id": staff_id},
            idempotency_key=idempotency_key,
        )

    def remove_assignee(
        self,
        ticket_id: str,
        staff_id: str,
        *,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """DELETE /v1/admin/tickets/{id}/assignees/{staffID} -> Ticket"""
        return self._client._request(
            "DELETE",
            f"/admin/tickets/{ticket_id}/assignees/{staff_id}",
            idempotency_key=idempotency_key,
        )

    def close(
        self, ticket_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/tickets/{id}/close -> Ticket"""
        return self._client._request(
            "POST",
            f"/admin/tickets/{ticket_id}/close",
            idempotency_key=idempotency_key,
        )


class AdminFleetResource(Resource):
    """Hypervisor fleet — clusters & nodes — /v1/admin (products:write)."""

    def list_clusters(self) -> List[JSON]:
        """GET /v1/admin/clusters -> [Cluster]"""
        return self._client._request("GET", "/admin/clusters")

    def create_cluster(
        self, cluster: JSON, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/clusters ClusterInput -> 201 Cluster"""
        return self._client._request(
            "POST", "/admin/clusters", json=cluster, idempotency_key=idempotency_key
        )

    def update_cluster(
        self,
        cluster_id: str,
        cluster: JSON,
        *,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """PATCH /v1/admin/clusters/{id} ClusterInput -> Cluster"""
        return self._client._request(
            "PATCH",
            f"/admin/clusters/{cluster_id}",
            json=cluster,
            idempotency_key=idempotency_key,
        )

    def delete_cluster(
        self, cluster_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/admin/clusters/{id} -> 204"""
        return self._client._request(
            "DELETE",
            f"/admin/clusters/{cluster_id}",
            idempotency_key=idempotency_key,
        )

    def test_cluster(
        self, cluster_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/clusters/{id}/test -> {status:"ok"}"""
        return self._client._request(
            "POST",
            f"/admin/clusters/{cluster_id}/test",
            idempotency_key=idempotency_key,
        )

    def discover_cluster(self, cluster_id: str) -> List[JSON]:
        """GET /v1/admin/clusters/{id}/discover -> [DiscoveredNode]"""
        return self._client._request("GET", f"/admin/clusters/{cluster_id}/discover")

    def list_guests(self, cluster_id: str) -> List[JSON]:
        """GET /v1/admin/clusters/{id}/guests -> [Guest]"""
        return self._client._request("GET", f"/admin/clusters/{cluster_id}/guests")

    def list_nodes(self, cluster_id: str) -> List[JSON]:
        """GET /v1/admin/clusters/{id}/nodes -> [Node]"""
        return self._client._request("GET", f"/admin/clusters/{cluster_id}/nodes")

    def create_node(
        self,
        cluster_id: str,
        *,
        node_name: str,
        node_type: str,
        subnet: str,
        gateway: str,
        enabled: Optional[bool] = None,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/clusters/{id}/nodes {node_name,node_type,subnet,gateway,enabled?} -> Node"""
        body: JSON = {
            "node_name": node_name,
            "node_type": node_type,
            "subnet": subnet,
            "gateway": gateway,
        }
        if enabled is not None:
            body["enabled"] = enabled
        return self._client._request(
            "POST",
            f"/admin/clusters/{cluster_id}/nodes",
            json=body,
            idempotency_key=idempotency_key,
        )

    def sync_ips(
        self,
        cluster_id: str,
        *,
        node_name: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/clusters/{id}/sync-ips {node_name} -> {added:int}"""
        return self._client._request(
            "POST",
            f"/admin/clusters/{cluster_id}/sync-ips",
            json={"node_name": node_name},
            idempotency_key=idempotency_key,
        )

    def delete_node(
        self, node_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/admin/nodes/{id} -> 204"""
        return self._client._request(
            "DELETE", f"/admin/nodes/{node_id}", idempotency_key=idempotency_key
        )

    def list_node_types(self) -> List[str]:
        """GET /v1/admin/node-types -> [string]"""
        return self._client._request("GET", "/admin/node-types")


class AdminResource(Resource):
    """Admin/staff operations. Core ops live here; auth/staff/tickets/fleet are
    nested sub-namespaces."""

    def __init__(self, client: Any) -> None:
        super().__init__(client)
        self.auth = AdminAuthResource(client)
        self.staff = AdminStaffResource(client)
        self.tickets = AdminTicketsResource(client)
        self.fleet = AdminFleetResource(client)

    # -- catalog management ---------------------------------------------

    def create_product(
        self, product: JSON, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/products ProductInput -> {id} (products:write)"""
        return self._client._request(
            "POST", "/admin/products", json=product, idempotency_key=idempotency_key
        )

    def delete_product(
        self, product_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/admin/products/{id} -> 204 (products:write)"""
        return self._client._request(
            "DELETE",
            f"/admin/products/{product_id}",
            idempotency_key=idempotency_key,
        )

    def create_plan(
        self, plan: JSON, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/plans PlanInput{...,node_type} -> {id} (products:write)"""
        return self._client._request(
            "POST", "/admin/plans", json=plan, idempotency_key=idempotency_key
        )

    def delete_plan(
        self, plan_id: str, *, idempotency_key: Optional[str] = None
    ) -> None:
        """DELETE /v1/admin/plans/{id} -> 204 (products:write)"""
        return self._client._request(
            "DELETE", f"/admin/plans/{plan_id}", idempotency_key=idempotency_key
        )

    # -- accounts --------------------------------------------------------

    def list_accounts(
        self, *, q: Optional[str] = None, limit: Optional[int] = None
    ) -> List[JSON]:
        """GET /v1/admin/accounts?q=&limit= -> [AccountRow] (users:read)"""
        return self._client._request(
            "GET", "/admin/accounts", params={"q": q, "limit": limit}
        )

    def ban_account(
        self,
        account_id: str,
        *,
        reason: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/accounts/{id}/ban {reason} -> {status:"banned"} (users:ban)"""
        return self._client._request(
            "POST",
            f"/admin/accounts/{account_id}/ban",
            json={"reason": reason},
            idempotency_key=idempotency_key,
        )

    def unban_account(
        self, account_id: str, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/accounts/{id}/unban -> {status:"active"} (users:ban)"""
        return self._client._request(
            "POST",
            f"/admin/accounts/{account_id}/unban",
            idempotency_key=idempotency_key,
        )

    def set_account_discount(
        self,
        account_id: str,
        *,
        pct: float,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/accounts/{id}/discount {pct float} -> {status:"ok"} (users:edit)"""
        return self._client._request(
            "POST",
            f"/admin/accounts/{account_id}/discount",
            json={"pct": pct},
            idempotency_key=idempotency_key,
        )

    def set_account_limit(
        self,
        account_id: str,
        *,
        limit: int,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/accounts/{id}/limit {limit int} -> {status:"ok"} (users:edit)"""
        return self._client._request(
            "POST",
            f"/admin/accounts/{account_id}/limit",
            json={"limit": limit},
            idempotency_key=idempotency_key,
        )

    def adjust_account_balance(
        self,
        account_id: str,
        *,
        amount_cents: int,
        reason: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/accounts/{id}/balance {amount_cents,reason} -> {status:"adjusted"} (billing:adjust)"""
        return self._client._request(
            "POST",
            f"/admin/accounts/{account_id}/balance",
            json={"amount_cents": amount_cents, "reason": reason},
            idempotency_key=idempotency_key,
        )

    def set_account_affiliate(
        self,
        account_id: str,
        *,
        pct: int,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/accounts/{id}/affiliate {pct int} -> {status:"ok"} (users:edit)"""
        return self._client._request(
            "POST",
            f"/admin/accounts/{account_id}/affiliate",
            json={"pct": pct},
            idempotency_key=idempotency_key,
        )

    # -- promotions / gift cards ----------------------------------------

    def create_promotion(
        self, promotion: JSON, *, idempotency_key: Optional[str] = None
    ) -> JSON:
        """POST /v1/admin/promotions PromotionInput -> {id} (promotions:write)"""
        return self._client._request(
            "POST",
            "/admin/promotions",
            json=promotion,
            idempotency_key=idempotency_key,
        )

    def create_gift_card(
        self,
        *,
        amount_cents: int,
        currency: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/gift-cards {amount_cents,currency} -> 201 {code} (billing:adjust)"""
        return self._client._request(
            "POST",
            "/admin/gift-cards",
            json={"amount_cents": amount_cents, "currency": currency},
            idempotency_key=idempotency_key,
        )

    # -- services --------------------------------------------------------

    def list_services(
        self, *, q: Optional[str] = None, limit: Optional[int] = None
    ) -> List[JSON]:
        """GET /v1/admin/services?q=&limit= -> [ServiceRow] (users:read)"""
        return self._client._request(
            "GET", "/admin/services", params={"q": q, "limit": limit}
        )

    def transfer_service(
        self,
        service_id: str,
        *,
        account_id: str,
        idempotency_key: Optional[str] = None,
    ) -> JSON:
        """POST /v1/admin/services/{id}/transfer {account_id} -> {status:"transferred"} (services:write)"""
        return self._client._request(
            "POST",
            f"/admin/services/{service_id}/transfer",
            json={"account_id": account_id},
            idempotency_key=idempotency_key,
        )

    # -- audit log -------------------------------------------------------

    def list_logs(self, *, limit: Optional[int] = None) -> List[JSON]:
        """GET /v1/admin/logs?limit= -> [StaffLog] (logs:read)"""
        return self._client._request("GET", "/admin/logs", params={"limit": limit})

    # -- shared credential reveal ---------------------------------------

    def reveal_credential(self, credential_id: str) -> JSON:
        """GET /v1/admin/credentials/{id} -> {secret} (policy:override)"""
        return self._client._request("GET", f"/admin/credentials/{credential_id}")
