"""Typed data models for the PalmaHost API.

Every domain object and request input named in the ``/v1`` API surface is
represented here as a :func:`~dataclasses.dataclass` with the *exact* field
names returned/accepted by the API. Money amounts are always integer minor
units (cents) in fields suffixed ``_cents``.

These models are convenience containers for callers that prefer attribute
access and static typing. The SDK transport returns the raw, already-unwrapped
JSON (``dict``/``list``); use :meth:`Model.from_dict` to hydrate a typed
instance, or :func:`dataclasses.asdict` / a model's ``to_dict`` to serialize.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type, TypeVar

T = TypeVar("T", bound="_Model")

JSON = Dict[str, Any]


class _Model:
    """Mixin providing tolerant (de)serialization helpers for dataclasses.

    ``from_dict`` keeps only fields declared on the dataclass (extra keys from
    the API are ignored, so the SDK keeps working when the API adds fields).
    ``to_dict`` drops ``None`` values so optional inputs are omitted from
    request bodies.
    """

    @classmethod
    def from_dict(cls: Type[T], data: JSON) -> T:
        names = {f.name for f in dataclasses.fields(cls)}  # type: ignore[arg-type]
        return cls(**{k: v for k, v in data.items() if k in names})  # type: ignore[call-arg]

    def to_dict(self, *, drop_none: bool = True) -> JSON:
        out = dataclasses.asdict(self)  # type: ignore[call-overload]
        if drop_none:
            return {k: v for k, v in out.items() if v is not None}
        return out


# ---------------------------------------------------------------------------
# Money
# ---------------------------------------------------------------------------


@dataclass
class Money(_Model):
    """An amount of money: integer minor units + ISO-4217 currency."""

    cents: int
    currency: str


# ---------------------------------------------------------------------------
# Catalog
# ---------------------------------------------------------------------------


@dataclass
class Product(_Model):
    id: str
    kind: str
    category: str
    name_i18n: Dict[str, str]
    description_i18n: Dict[str, str]
    active: bool
    sort_order: int


@dataclass
class Plan(_Model):
    id: str
    product_id: str
    code: str
    specs: JSON
    base_price_cents_month: int
    popular: bool
    available_locations: List[str]
    active: bool
    hourly_price_cents: Optional[int] = None


@dataclass
class Location(_Model):
    id: str
    code: str
    name: str
    country: str
    flag: str
    active: bool
    ip_block_cidr: Optional[str] = None


# ---------------------------------------------------------------------------
# Auth / sessions / tokens
# ---------------------------------------------------------------------------


@dataclass
class User(_Model):
    id: str
    email: str
    name: str
    company_name: Optional[str] = None
    language: Optional[str] = None
    created_at: Optional[str] = None


@dataclass
class Session(_Model):
    id: str
    user_id: str
    created_at: str
    last_seen_at: str
    device: Optional[str] = None
    ip: Optional[str] = None
    user_agent: Optional[str] = None
    revoked_at: Optional[str] = None


@dataclass
class APIToken(_Model):
    id: str
    account_id: str
    name: str
    prefix: str
    scopes: List[str]
    created_at: str
    ip_allowlist: Optional[List[str]] = None
    rate_limit_rpm: Optional[int] = None
    expires_at: Optional[str] = None
    last_used_at: Optional[str] = None
    revoked_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Account / team / groups
# ---------------------------------------------------------------------------


@dataclass
class AccountProfile(_Model):
    id: str
    primary_user_id: str
    name: str
    email: str
    company_name: str
    tax_id: str
    billing_address: JSON
    balance: Money
    currency: str
    language: str
    service_limit: int
    status: str
    notification_channels: List[str]
    created_at: str
    updated_at: str
    holded_contact_id: Optional[str] = None
    ban_reason: Optional[str] = None


@dataclass
class TeamMember(_Model):
    user_id: str
    account_id: str
    email: str
    name: str
    role_in_account: str
    permissions: List[str]
    status: str
    created_at: str
    last_login_at: Optional[str] = None


@dataclass
class ServiceGroup(_Model):
    id: str
    name: str
    services_count: int
    created_at: str


# ---------------------------------------------------------------------------
# Billing / invoices / promotions / gift cards
# ---------------------------------------------------------------------------


@dataclass
class Transaction(_Model):
    id: str
    type: str
    account_id: str
    amount_cents: int
    balance_after_cents: int
    currency: str
    created_at: str
    service_id: Optional[str] = None
    payment_id: Optional[str] = None
    reason: Optional[str] = None
    staff_id: Optional[str] = None


@dataclass
class Invoice(_Model):
    id: str
    number: str
    total_cents: int
    currency: str
    status: str
    issued_at: Optional[str] = None


@dataclass
class AutoTopup(_Model):
    enabled: bool
    threshold_cents: int
    amount_cents: int
    method_id: Optional[str] = None


@dataclass
class GiftCard(_Model):
    id: str
    amount_cents: int
    currency: str
    created_at: str
    redeemed_by: Optional[str] = None
    redeemed_at: Optional[str] = None
    expires_at: Optional[str] = None
    created_by_staff: Optional[str] = None


@dataclass
class Promotion(_Model):
    id: str
    type: str
    value: Any
    code: str
    usage: str
    max_uses: int
    used_count: int
    created_at: str
    expires_at: Optional[str] = None
    conditions: Optional[JSON] = None
    bonus_per_cents: Optional[int] = None


# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------


@dataclass
class Instance(_Model):
    id: str
    account_id: str
    plan_id: str
    location_id: str
    kind: str
    label: str
    hostname: str
    status: str
    billing_period: str
    unit_price_locked_cents: int
    hypervisor: str
    external_id: str
    external_node: str
    os_image: str
    primary_ip: str
    config: JSON
    created_at: str
    updated_at: str
    price_locked_at: Optional[str] = None
    next_renewal_at: Optional[str] = None
    suspended_at: Optional[str] = None
    grace_until: Optional[str] = None
    terminated_at: Optional[str] = None
    last_charged_at: Optional[str] = None
    group_id: Optional[str] = None


@dataclass
class ServerStatus(_Model):
    power_state: str
    cpu: float
    maxcpu: float
    mem: int
    maxmem: int
    disk: int
    maxdisk: int
    netin: int
    netout: int
    uptime: int


# ---------------------------------------------------------------------------
# Network
# ---------------------------------------------------------------------------


@dataclass
class IP(_Model):
    id: str
    service_id: str
    address: str
    version: int
    is_primary: bool
    rdns: str
    created_at: str
    block_id: Optional[str] = None


@dataclass
class FirewallRule(_Model):
    id: str
    service_id: str
    direction: str
    action: str
    protocol: str
    port_range: str
    source_cidr: str
    priority: int
    comment: str
    created_at: str


@dataclass
class PrivateNetwork(_Model):
    id: str
    account_id: str
    name: str
    cidr: str
    services: List[str]
    created_at: str
    vlan: Optional[int] = None
    location_id: Optional[str] = None


# ---------------------------------------------------------------------------
# Snapshots / backups
# ---------------------------------------------------------------------------


@dataclass
class Snapshot(_Model):
    id: str
    service_id: str
    name: str
    external_id: str
    size_bytes: int
    status: str
    created_at: str


@dataclass
class Backup(_Model):
    id: str
    service_id: str
    schedule: str
    retention: int
    external_id: str
    status: str
    last_run_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Monitoring
# ---------------------------------------------------------------------------


@dataclass
class MetricPoint(_Model):
    service_id: str
    ts: str
    cpu_pct: float
    ram_bytes: int
    disk_bytes: int
    net_in_bytes: int
    net_out_bytes: int


@dataclass
class CloudAlert(_Model):
    id: str
    account_id: str
    name: str
    metric: str
    operator: str
    threshold: float
    duration_seconds: int
    cooldown_seconds: int
    target_type: str
    action: str
    channel: str
    description: Optional[str] = None
    service_id: Optional[str] = None


# ---------------------------------------------------------------------------
# DDoS
# ---------------------------------------------------------------------------


@dataclass
class DdosProfile(_Model):
    code: str
    name_i18n: Dict[str, str]


@dataclass
class DdosEvent(_Model):
    vector: str
    volume_mbps: float
    pps: int
    started_at: str
    ended_at: Optional[str] = None


# ---------------------------------------------------------------------------
# SSH keys
# ---------------------------------------------------------------------------


@dataclass
class Key(_Model):
    id: str
    account_id: str
    name: str
    public_key: str
    fingerprint: str
    created_at: str


# ---------------------------------------------------------------------------
# Webhooks
# ---------------------------------------------------------------------------


@dataclass
class Endpoint(_Model):
    id: str
    account_id: str
    url: str
    events: List[str]
    active: bool


@dataclass
class Delivery(_Model):
    id: str
    webhook_id: str
    event_id: str
    status: str
    attempts: int
    response_code: Optional[int] = None


# ---------------------------------------------------------------------------
# Affiliate
# ---------------------------------------------------------------------------


@dataclass
class Affiliate(_Model):
    account_id: str
    code: str
    pct: float
    clicks: int
    signups: int
    conversions: int
    earnings_cents: int


@dataclass
class AffiliatePayout(_Model):
    id: str
    account_id: str
    amount_cents: int
    status: str


# ---------------------------------------------------------------------------
# Support / KB / shared credentials
# ---------------------------------------------------------------------------


@dataclass
class Ticket(_Model):
    id: str
    account_id: str
    subject: str
    department: str
    priority: str
    status: str
    created_at: str
    updated_at: str
    assigned_staff_id: Optional[str] = None
    assignee_name: Optional[str] = None
    requester_name: Optional[str] = None
    requester_email: Optional[str] = None
    assignees: Optional[List[Any]] = None


@dataclass
class TicketMessage(_Model):
    id: str
    ticket_id: str
    author_type: str
    author_id: str
    body: str
    internal: bool
    created_at: str
    author_name: Optional[str] = None


@dataclass
class KBArticle(_Model):
    slug: str
    title: str
    excerpt: str
    title_i18n: Dict[str, str]
    body_i18n: Dict[str, str]
    category: str
    published: bool
    updated_at: str


@dataclass
class SharedCredential(_Model):
    id: str
    account_id: str
    label: str
    created_by: str
    expires_at: str
    created_at: str
    ticket_id: Optional[str] = None
    revealed_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Admin / staff
# ---------------------------------------------------------------------------


@dataclass
class StaffMember(_Model):
    id: str
    email: str
    name: str
    role: str
    status: str
    created_at: str
    last_login_at: Optional[str] = None


@dataclass
class AccountRow(_Model):
    id: str
    company_name: str
    email: str
    balance_cents: int
    status: str
    global_discount_pct: float


@dataclass
class ServiceRow(_Model):
    id: str
    account_id: str
    hostname: str
    status: str
    plan_id: str
    location_id: str


@dataclass
class StaffLog(_Model):
    id: str
    staff_id: str
    action: str
    target_type: str
    target_id: str
    ip: str
    metadata: JSON


# ---------------------------------------------------------------------------
# Fleet (admin)
# ---------------------------------------------------------------------------


@dataclass
class Cluster(_Model):
    id: str
    name: str
    location_id: str
    kind: str
    endpoint: str
    token_id: str
    has_secret: bool
    storage: str
    bridge: str
    template_node: str
    templates: JSON
    enabled: bool
    created_at: str
    updated_at: str


@dataclass
class Node(_Model):
    id: str
    cluster_id: str
    node_name: str
    node_type: str
    subnet: str
    gateway: str
    enabled: bool
    created_at: str


@dataclass
class DiscoveredNode(_Model):
    """A node discovered on a cluster (shape is hypervisor-dependent)."""

    name: str = ""
    data: JSON = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: JSON) -> "DiscoveredNode":
        return cls(name=str(data.get("name", "")), data=dict(data))


@dataclass
class Guest(_Model):
    """A guest (VM/container) on a cluster (shape is hypervisor-dependent)."""

    data: JSON = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: JSON) -> "Guest":
        return cls(data=dict(data))


# ---------------------------------------------------------------------------
# Request inputs (named bodies in the API surface)
# ---------------------------------------------------------------------------


@dataclass
class ProductInput(_Model):
    kind: str
    category: str
    name_i18n: Dict[str, str]
    description_i18n: Optional[Dict[str, str]] = None
    active: Optional[bool] = None
    sort_order: Optional[int] = None


@dataclass
class PlanInput(_Model):
    product_id: str
    code: str
    specs: JSON
    base_price_cents_month: int
    node_type: str
    hourly_price_cents: Optional[int] = None
    popular: Optional[bool] = None
    available_locations: Optional[List[str]] = None
    active: Optional[bool] = None


@dataclass
class PromotionInput(_Model):
    type: str
    value: Any
    code: str
    max_uses: Optional[int] = None
    expires_at: Optional[str] = None
    conditions: Optional[JSON] = None
    bonus_per_cents: Optional[int] = None


@dataclass
class ClusterInput(_Model):
    name: str
    location_id: str
    kind: str
    endpoint: str
    token_id: str
    token_secret: str
    storage: str
    bridge: str
    template_node: str
    templates: JSON
    enabled: Optional[bool] = None
