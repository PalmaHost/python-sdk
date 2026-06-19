"""PalmaHost Python SDK.

A typed, httpx-based synchronous client covering the entire PalmaHost ``/v1``
API. Endpoints are grouped onto resource namespaces on the client, e.g.::

    from palmahost import Client

    with Client(token="ph_live_...") as ph:
        services = ph.services.list()
        instance = ph.services.create(
            plan_id="plan_...",
            location_id="loc_...",
            label="web-1",
            hostname="web-1.example.com",
            os_image="ubuntu-24.04",
            billing_period="monthly",
            ssh_key_ids=["ssh_..."],
        )
        balance = ph.billing.balance()
"""

from __future__ import annotations

from ._client import DEFAULT_BASE_URL, Client
from .errors import PalmaHostError
from .models import (
    Affiliate,
    AffiliatePayout,
    APIToken,
    AccountProfile,
    AccountRow,
    AutoTopup,
    Backup,
    CloudAlert,
    Cluster,
    ClusterInput,
    DdosEvent,
    DdosProfile,
    Delivery,
    DiscoveredNode,
    Endpoint,
    FirewallRule,
    GiftCard,
    Guest,
    Instance,
    Invoice,
    IP,
    KBArticle,
    Key,
    Location,
    MetricPoint,
    Money,
    Node,
    Plan,
    PlanInput,
    PrivateNetwork,
    Product,
    ProductInput,
    Promotion,
    PromotionInput,
    ServerStatus,
    ServiceGroup,
    ServiceRow,
    Session,
    SharedCredential,
    Snapshot,
    StaffLog,
    StaffMember,
    TeamMember,
    Ticket,
    TicketMessage,
    Transaction,
    User,
)

__all__ = [
    "Client",
    "PalmaHostError",
    "DEFAULT_BASE_URL",
    # models
    "Money",
    "Product",
    "Plan",
    "Location",
    "User",
    "Session",
    "APIToken",
    "AccountProfile",
    "TeamMember",
    "ServiceGroup",
    "Transaction",
    "Invoice",
    "AutoTopup",
    "GiftCard",
    "Promotion",
    "Instance",
    "ServerStatus",
    "IP",
    "FirewallRule",
    "PrivateNetwork",
    "Snapshot",
    "Backup",
    "MetricPoint",
    "CloudAlert",
    "DdosProfile",
    "DdosEvent",
    "Key",
    "Endpoint",
    "Delivery",
    "Affiliate",
    "AffiliatePayout",
    "Ticket",
    "TicketMessage",
    "KBArticle",
    "SharedCredential",
    "StaffMember",
    "AccountRow",
    "ServiceRow",
    "StaffLog",
    "Cluster",
    "Node",
    "DiscoveredNode",
    "Guest",
    # inputs
    "ProductInput",
    "PlanInput",
    "PromotionInput",
    "ClusterInput",
]

__version__ = "0.1.0"
