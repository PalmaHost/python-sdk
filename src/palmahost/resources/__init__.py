"""Resource namespaces for the PalmaHost SDK, grouped by API domain."""

from __future__ import annotations

from .account import AccountResource
from .admin import (
    AdminAuthResource,
    AdminFleetResource,
    AdminResource,
    AdminStaffResource,
    AdminTicketsResource,
)
from .affiliate import AffiliateResource
from .auth import AuthResource
from .billing import BillingResource
from .catalog import CatalogResource
from .ddos import DdosResource
from .monitoring import MonitoringResource
from .network import NetworkResource
from .services import ServicesResource
from .snapshots import SnapshotsResource
from .ssh_keys import SSHKeysResource
from .support import SupportResource
from .tokens import TokensResource
from .webhooks import WebhooksResource

__all__ = [
    "AccountResource",
    "AdminResource",
    "AdminAuthResource",
    "AdminFleetResource",
    "AdminStaffResource",
    "AdminTicketsResource",
    "AffiliateResource",
    "AuthResource",
    "BillingResource",
    "CatalogResource",
    "DdosResource",
    "MonitoringResource",
    "NetworkResource",
    "ServicesResource",
    "SnapshotsResource",
    "SSHKeysResource",
    "SupportResource",
    "TokensResource",
    "WebhooksResource",
]
