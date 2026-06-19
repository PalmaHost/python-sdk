<div align="center">

<img src="../../brand/palmahost-isotipo-orange.png" alt="PalmaHost" width="96" />

# PalmaHost · Python SDK

**The official, fully-typed Python client for the PalmaHost `/v1` API.**

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)
![httpx](https://img.shields.io/badge/httpx-%E2%89%A50.24-2A6DB2?style=flat-square)
![Typed](https://img.shields.io/badge/typing-py.typed%20(PEP%20561)-3776AB?style=flat-square)
![PalmaHost](https://img.shields.io/badge/PalmaHost-Cloud-F29301?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-555?style=flat-square)

[English](README.md) · [Español](README.ES.md)

</div>

---

`palmahost` is the official Python client for the [PalmaHost](https://palmahost.sh)
Cloud API. It is a thin, **synchronous**, **fully-typed** wrapper over
[httpx](https://www.python-httpx.org/) that maps the entire `/v1` API onto
**15 resource namespaces** hanging off a single `Client` — `client.services`,
`client.billing`, `client.network`, `client.admin.fleet`, and so on.

## ✨ Highlights

- 🧱 **Typed `@dataclass` models** for every domain object and request input — exact API field names, `py.typed` shipped (PEP 561), so editors and type checkers see through it.
- 🔁 **Automatic `Idempotency-Key`** on every write (`POST`/`PUT`/`PATCH`/`DELETE`): a fresh `uuid4` so retries are safe. Override per call with `idempotency_key=`.
- 💥 **Typed `PalmaHostError`** carrying `message`, `code`, `status_code`, `docs`, and the raw `details`.
- 🧹 **`{data}` envelope unwrapped** for you — methods return the payload directly (a `dict` or a `list`); `204 No Content` returns `None`.
- 🚪 **Context-manager support** — `with Client(...) as client:` closes the connection pool for you.
- 📄 **Cursor pagination** helpers and **money as integer cents** throughout (`*_cents` fields).
- 🪶 **One dependency** (`httpx`). Sync only, no event loop required.

## 📚 Table of contents

- [Install](#-install)
- [Quick start](#-quick-start)
- [Resource map](#-resource-map)
- [Configuration](#%EF%B8%8F-configuration)
- [Authentication](#-authentication)
- [Errors](#-errors)
- [Pagination](#-pagination)
- [Context manager](#-context-manager)
- [Typed models](#-typed-models)
- [The PalmaHost Cloud monorepo](#-the-palmahost-cloud-monorepo)

## 📦 Install

```bash
pip install palmahost
```

Requires **Python 3.9+** and pulls in a single dependency, **`httpx>=0.24`**.

Install from a checkout of the monorepo:

```bash
pip install -e sdks/python
```

> [!TIP]
> The package ships a `py.typed` marker (PEP 561). Type checkers like
> **mypy** and **pyright** resolve the bundled annotations with no stubs needed.

## 🚀 Quick start

```python
from palmahost import Client, PalmaHostError

# token: an API token (ph_live_…) or an access JWT.
# base_url defaults to https://my.palmahost.sh/v1
with Client(token="ph_live_…") as client:
    try:
        # List your services (returns a list of dicts).
        services = client.services.list()
        print(f"You have {len(services)} services")

        # Provision a service — note the real field shape.
        instance = client.services.create(
            plan_id="plan_01h…",
            location_id="loc_01h…",
            label="web-1",
            hostname="web-1.example.com",
            os_image="ubuntu-24.04",
            billing_period="monthly",   # hourly | monthly | quarterly | semiannual | annual
            ssh_key_ids=["ssh_01h…"],
        )
        print(instance["id"], instance["status"])

        # Power actions (auto Idempotency-Key, returns 202 ack).
        client.services.reboot(instance["id"])

        # Balance is the canonical Money shape — integer cents.
        balance = client.billing.balance()          # {"cents": 5000, "currency": "EUR"}
        print(f"{balance['cents'] / 100:.2f} {balance['currency']}")

    except PalmaHostError as err:
        print(f"API error: {err.message} (code={err.code}, status={err.status_code})")
        if err.docs:
            print(f"See: {err.docs}")
```

> [!NOTE]
> IDs are prefixed (`srv_`, `plan_`, `loc_`, `ssh_`, `acc_`…). Money is always
> **integer minor units** (cents) in fields/keys suffixed `_cents`.

## 🗺 Resource map

Every namespace hangs off the `Client`. All write methods accept an optional
`idempotency_key=` keyword.

| Namespace | What it covers | Representative methods |
|---|---|---|
| `client.catalog` | Public products, plans, locations, latency, ping | `list_products()`, `list_plans(product_id=…)`, `list_locations()`, `location_latency(id)`, `ping()` |
| `client.auth` | Register/login/logout/refresh, sessions, password, TOTP, passkeys | `login(email=, password=, totp_code=)`, `register(…)`, `refresh()`, `list_sessions()`, `totp_enroll()` |
| `client.tokens` | Account-scoped API tokens (session-only) | `list()`, `create(name=, scopes=[…])`, `delete(id)` |
| `client.account` | Profile, preferences, support PIN, team, IP allowlist, groups | `get()`, `update(…)`, `set_preferences(…)`, `list_team()`, `add_team_member(…)`, `set_ip_allowlist(cidrs=…)` |
| `client.billing` | Balance, transactions, top-up, invoices, auto-topup, gift cards, promo validation | `balance()`, `list_transactions(…)`, `topup(…)`, `list_invoices()`, `invoice_pdf(id)`, `redeem_gift_card(code=)` |
| `client.services` | Full instance lifecycle | `list()`, `create(…)`, `get(id)`, `rename(…)`, `reboot/shutdown/start(id)`, `resize(…)`, `clone(…)`, `renew(id)`, `reinstall(…)`, `status(id)`, `credentials(id)`, `console(id)` |
| `client.network` | IPs, rDNS, firewall (+ import/export), private networks | `list_ips(id)`, `set_rdns(…)`, `create_firewall_rule(…)`, `export_firewall(id)`, `create_private_network(…)` |
| `client.snapshots` | Snapshots and scheduled backups | `list(id)`, `create(id, name=)`, `restore(id)`, `delete(id)`, `list_backups(id)`, `create_backup(…)` |
| `client.monitoring` | Metrics (+ SSE stream URL) and cloud alerts | `metrics(id, from_=, to=)`, `metrics_stream_url(id)`, `list_alerts()`, `create_alert(…)`, `delete_alert(id)` |
| `client.ddos` | DDoS profiles, per-service profile, attack events | `list_profiles()`, `get_service_profile(id)`, `set_service_profile(id, profile=)`, `list_events(id)` |
| `client.ssh_keys` | SSH keys and per-service attach/detach | `list()`, `create(name=, public_key=)`, `delete(id)`, `attach(service_id, key_id)`, `detach(service_id, key_id)` |
| `client.webhooks` | Webhook endpoints, deliveries, test sends | `list()`, `create(url=, events=[…])`, `delete(id)`, `list_deliveries(id)`, `test(id)` |
| `client.affiliate` | Enroll, tracking, payouts | `get()`, `enroll()`, `track_click(code=)`, `track_conversion(…)`, `list_payouts()`, `request_payout()` |
| `client.support` | Tickets, knowledge base, shared credentials | `list_tickets()`, `create_ticket(…)`, `get_ticket(id)`, `add_message(…)`, `search_kb(q=)`, `share_credential(…)` |
| `client.admin` | Staff operations + sub-namespaces (below) | `list_accounts(…)`, `ban_account(…)`, `adjust_account_balance(…)`, `create_plan(…)`, `list_logs()` |

The `admin` namespace nests four sub-namespaces:

| Sub-namespace | What it covers | Representative methods |
|---|---|---|
| `client.admin.auth` | Staff auth + account impersonation | `login(email=, password=, totp_code=)`, `refresh()`, `impersonate(account_id)` |
| `client.admin.staff` | Staff member management | `list()`, `create(email=, password=, name=, role=)` |
| `client.admin.tickets` | Cross-account support queue | `list(status=)`, `get(id)`, `reply(id, body=)`, `note(id, body=)`, `assign(id, staff_id=)`, `close(id)` |
| `client.admin.fleet` | Hypervisor clusters & nodes | `list_clusters()`, `create_cluster(…)`, `discover_cluster(id)`, `list_nodes(id)`, `create_node(…)`, `sync_ips(…)` |

<details>
<summary><strong>Typed models</strong> exported from <code>palmahost</code></summary>

`Money`, `Product`, `Plan`, `Location`, `User`, `Session`, `APIToken`,
`AccountProfile`, `TeamMember`, `ServiceGroup`, `Transaction`, `Invoice`,
`AutoTopup`, `GiftCard`, `Promotion`, `Instance`, `ServerStatus`, `IP`,
`FirewallRule`, `PrivateNetwork`, `Snapshot`, `Backup`, `MetricPoint`,
`CloudAlert`, `DdosProfile`, `DdosEvent`, `Key`, `Endpoint`, `Delivery`,
`Affiliate`, `AffiliatePayout`, `Ticket`, `TicketMessage`, `KBArticle`,
`SharedCredential`, `StaffMember`, `AccountRow`, `ServiceRow`, `StaffLog`,
`Cluster`, `Node`, `DiscoveredNode`, `Guest` — plus request inputs
`ProductInput`, `PlanInput`, `PromotionInput`, `ClusterInput`.

</details>

## ⚙️ Configuration

The client is configured through `Client(...)` arguments:

| Argument | Type | Default | Purpose |
|---|---|---|---|
| `token` | `str` | *(required)* | Bearer token — an API token (`ph_live_…`) or an access JWT. |
| `base_url` | `str` | `https://my.palmahost.sh/v1` | API root, **including** the `/v1` version path. |
| `timeout` | `float` | `30.0` | Request timeout in seconds (applies to all phases). |
| `http_client` | `httpx.Client \| None` | `None` | Supply a pre-configured `httpx.Client` (transport, proxies, limits). When given, `timeout` is ignored for transport, but `base_url` is still used to build request paths. |

```python
import httpx
from palmahost import Client

# Bring your own httpx.Client (e.g. custom transport / proxy / limits).
client = Client(
    token="ph_live_…",
    http_client=httpx.Client(
        base_url="https://my.palmahost.sh/v1",
        timeout=httpx.Timeout(10.0, connect=5.0),
    ),
)
```

> [!IMPORTANT]
> When you pass `http_client`, set its `base_url` to the same value you pass as
> the SDK's `base_url` — the SDK builds request paths against `base_url`, and the
> transport's own `base_url` is what actually resolves them.

## 🔐 Authentication

Every request sends `Authorization: Bearer <token>`. The token may be:

- an **API token** (`ph_live_…`) — account-scoped to its granted scopes; or
- an **access JWT** obtained from `client.auth.login(...)` / `client.admin.auth.login(...)`.

Write verbs (`POST`/`PUT`/`PATCH`/`DELETE`) automatically include a fresh
`Idempotency-Key` (`uuid4`) so they can be retried safely. Pass `idempotency_key=`
to any write method to set it yourself:

```python
client.services.reboot("srv_01h…", idempotency_key="reboot-srv-01h-2026-05-30")
```

> [!NOTE]
> API tokens can never manage tokens. `client.tokens.*` and the user
> `client.auth` session/passkey/TOTP endpoints require a browser/staff session.

## 💥 Errors

API failures (an `{"error": …}` body or a non-2xx response) raise
`PalmaHostError`:

```python
from palmahost import Client, PalmaHostError

with Client(token="ph_live_…") as client:
    try:
        client.services.get("srv_does_not_exist")
    except PalmaHostError as err:
        print(err)               # "<message> (code=…) (status=404)"
        print(err.message)       # human-readable description
        print(err.code)          # e.g. "NOT_FOUND" / "VALIDATION_ERROR"
        print(err.status_code)   # HTTP status, e.g. 404
        print(err.docs)          # docs URL for the error code, if provided
        print(err.details)       # raw {"error": …} object from the body
```

The API reports failures as `{"error": {"code", "message", "docs"}}`; those
fields map straight onto the exception.

## 📄 Pagination

List endpoints that paginate accept `cursor=` and `limit=` and return the items
directly. The response envelope's `meta` carries `cursor` / `has_more` / `total`;
walk pages by passing the previous cursor:

```python
from palmahost import Client

with Client(token="ph_live_…") as client:
    cursor = None
    all_services = []
    while True:
        page = client.services.list(limit=50, cursor=cursor)
        all_services.extend(page)
        # The next cursor is the id of the last item on this page.
        if len(page) < 50:
            break
        cursor = page[-1]["id"]

    print(f"Fetched {len(all_services)} services")
```

> [!TIP]
> Binary endpoints (e.g. `client.billing.invoice_pdf(id)` and
> `client.network.export_firewall(id)`) return raw `bytes`, not JSON — write them
> straight to a file.

## 🚪 Context manager

The `Client` owns an `httpx.Client` connection pool. Use it as a context manager
so the pool is closed for you — or call `client.close()` explicitly when you
created it yourself:

```python
from palmahost import Client

with Client(token="ph_live_…") as client:
    locations = client.catalog.list_locations()

# Equivalent without the `with` block:
client = Client(token="ph_live_…")
try:
    locations = client.catalog.list_locations()
finally:
    client.close()
```

> [!NOTE]
> When you pass your own `http_client`, the SDK does **not** close it — you own
> its lifecycle.

## 🧱 Typed models

The transport returns raw, already-unwrapped JSON (`dict`/`list`) for speed and
flexibility. When you want attribute access and static typing, hydrate a model
with `from_dict()`; serialize back with `to_dict()` (which drops `None`s) or
`dataclasses.asdict`:

```python
from palmahost import Client, Instance

with Client(token="ph_live_…") as client:
    raw = client.services.get("srv_01h…")     # dict
    service = Instance.from_dict(raw)          # typed dataclass
    print(service.hostname, service.unit_price_locked_cents)
```

`from_dict()` is tolerant: it ignores unknown keys, so your code keeps working
when the API adds fields. Money values are integer cents in `*_cents` fields.

## 🧭 The PalmaHost Cloud monorepo

This is one surface of the PalmaHost Cloud platform. Explore the rest:

| Surface | What it is |
|---|---|
| [**Platform**](../../README.md) | Overview + architecture of the whole monorepo |
| [API](../../api/README.md) | Go backend — the `/v1` API (source of truth) |
| [Web panel](../../web/README.md) | Next.js customer panel |
| [CLI](../../cli/README.md) | `ph` command-line tool |
| [Go SDK](../../sdks/go/README.md) · [JS/TS SDK](../../sdks/js/README.md) · [Python SDK](../../sdks/python/README.md) | Official client libraries |
| [MCP server](../../mcp/README.md) | Model Context Protocol server for AI agents |
| [Terraform provider](../../terraform/README.md) | Infrastructure as code |

<sub>© PalmaHost — Proprietary. Built API-first.</sub>
