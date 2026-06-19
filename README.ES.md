<div align="center">

<img src="../../brand/palmahost-isotipo-orange.png" alt="PalmaHost" width="96" />

# PalmaHost · SDK de Python

**El cliente oficial de Python, totalmente tipado, para la API `/v1` de PalmaHost.**

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)
![httpx](https://img.shields.io/badge/httpx-%E2%89%A50.24-2A6DB2?style=flat-square)
![Typed](https://img.shields.io/badge/typing-py.typed%20(PEP%20561)-3776AB?style=flat-square)
![PalmaHost](https://img.shields.io/badge/PalmaHost-Cloud-F29301?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-555?style=flat-square)

[English](README.md) · [Español](README.ES.md)

</div>

---

`palmahost` es el cliente oficial de Python para la API de
[PalmaHost](https://palmahost.sh) Cloud. Es un envoltorio fino, **síncrono** y
**totalmente tipado** sobre [httpx](https://www.python-httpx.org/) que mapea toda
la API `/v1` en **15 espacios de nombres de recursos** colgados de un único
`Client` — `client.services`, `client.billing`, `client.network`,
`client.admin.fleet`, etc.

## ✨ Lo destacado

- 🧱 **Modelos `@dataclass` tipados** para cada objeto de dominio y cuerpo de petición — con los nombres de campo exactos de la API y el marcador `py.typed` incluido (PEP 561), para que editores y verificadores de tipos lo entiendan.
- 🔁 **`Idempotency-Key` automática** en cada escritura (`POST`/`PUT`/`PATCH`/`DELETE`): un `uuid4` nuevo para que los reintentos sean seguros. Sobrescríbela por llamada con `idempotency_key=`.
- 💥 **`PalmaHostError` tipado** que expone `message`, `code`, `status_code`, `docs` y el `details` en bruto.
- 🧹 **Sobre `{data}` desempaquetado** por ti — los métodos devuelven el contenido directamente (un `dict` o una `list`); `204 No Content` devuelve `None`.
- 🚪 **Soporte de gestor de contexto** — `with Client(...) as client:` cierra el pool de conexiones por ti.
- 📄 **Paginación por cursor** y **dinero como enteros en céntimos** en toda la API (campos `*_cents`).
- 🪶 **Una sola dependencia** (`httpx`). Solo síncrono, sin bucle de eventos.

## 📚 Índice

- [Instalación](#-instalación)
- [Inicio rápido](#-inicio-rápido)
- [Mapa de recursos](#-mapa-de-recursos)
- [Configuración](#%EF%B8%8F-configuración)
- [Autenticación](#-autenticación)
- [Errores](#-errores)
- [Paginación](#-paginación)
- [Gestor de contexto](#-gestor-de-contexto)
- [Modelos tipados](#-modelos-tipados)
- [El monorepo de PalmaHost Cloud](#-el-monorepo-de-palmahost-cloud)

## 📦 Instalación

```bash
pip install palmahost
```

Requiere **Python 3.9+** y arrastra una única dependencia, **`httpx>=0.24`**.

Instalación desde una copia del monorepo:

```bash
pip install -e sdks/python
```

> [!TIP]
> El paquete incluye el marcador `py.typed` (PEP 561). Verificadores de tipos
> como **mypy** y **pyright** resuelven las anotaciones incluidas sin necesidad
> de stubs.

## 🚀 Inicio rápido

```python
from palmahost import Client, PalmaHostError

# token: un token de API (ph_live_…) o un JWT de acceso.
# base_url usa por defecto https://my.palmahost.sh/v1
with Client(token="ph_live_…") as client:
    try:
        # Lista tus servicios (devuelve una lista de dicts).
        services = client.services.list()
        print(f"Tienes {len(services)} servicios")

        # Aprovisiona un servicio — fíjate en la forma real de los campos.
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

        # Acciones de energía (Idempotency-Key automática, devuelve un ack 202).
        client.services.reboot(instance["id"])

        # El saldo usa la forma canónica Money — enteros en céntimos.
        balance = client.billing.balance()          # {"cents": 5000, "currency": "EUR"}
        print(f"{balance['cents'] / 100:.2f} {balance['currency']}")

    except PalmaHostError as err:
        print(f"Error de la API: {err.message} (code={err.code}, status={err.status_code})")
        if err.docs:
            print(f"Ver: {err.docs}")
```

> [!NOTE]
> Los IDs llevan prefijo (`srv_`, `plan_`, `loc_`, `ssh_`, `acc_`…). El dinero
> siempre está en **unidades mínimas enteras** (céntimos), en campos/claves con
> sufijo `_cents`.

## 🗺 Mapa de recursos

Cada espacio de nombres cuelga del `Client`. Todos los métodos de escritura
aceptan el parámetro opcional `idempotency_key=`.

| Espacio de nombres | Qué cubre | Métodos representativos |
|---|---|---|
| `client.catalog` | Productos, planes, ubicaciones, latencia y ping (público) | `list_products()`, `list_plans(product_id=…)`, `list_locations()`, `location_latency(id)`, `ping()` |
| `client.auth` | Registro/login/logout/refresh, sesiones, contraseña, TOTP, passkeys | `login(email=, password=, totp_code=)`, `register(…)`, `refresh()`, `list_sessions()`, `totp_enroll()` |
| `client.tokens` | Tokens de API con ámbito de cuenta (solo sesión) | `list()`, `create(name=, scopes=[…])`, `delete(id)` |
| `client.account` | Perfil, preferencias, PIN de soporte, equipo, lista IP, grupos | `get()`, `update(…)`, `set_preferences(…)`, `list_team()`, `add_team_member(…)`, `set_ip_allowlist(cidrs=…)` |
| `client.billing` | Saldo, transacciones, recargas, facturas, auto-recarga, tarjetas regalo, validación de promos | `balance()`, `list_transactions(…)`, `topup(…)`, `list_invoices()`, `invoice_pdf(id)`, `redeem_gift_card(code=)` |
| `client.services` | Ciclo de vida completo de la instancia | `list()`, `create(…)`, `get(id)`, `rename(…)`, `reboot/shutdown/start(id)`, `resize(…)`, `clone(…)`, `renew(id)`, `reinstall(…)`, `status(id)`, `credentials(id)`, `console(id)` |
| `client.network` | IPs, rDNS, firewall (+ importar/exportar), redes privadas | `list_ips(id)`, `set_rdns(…)`, `create_firewall_rule(…)`, `export_firewall(id)`, `create_private_network(…)` |
| `client.snapshots` | Snapshots y copias de seguridad programadas | `list(id)`, `create(id, name=)`, `restore(id)`, `delete(id)`, `list_backups(id)`, `create_backup(…)` |
| `client.monitoring` | Métricas (+ URL de stream SSE) y alertas de nube | `metrics(id, from_=, to=)`, `metrics_stream_url(id)`, `list_alerts()`, `create_alert(…)`, `delete_alert(id)` |
| `client.ddos` | Perfiles DDoS, perfil por servicio, eventos de ataque | `list_profiles()`, `get_service_profile(id)`, `set_service_profile(id, profile=)`, `list_events(id)` |
| `client.ssh_keys` | Claves SSH y vincular/desvincular por servicio | `list()`, `create(name=, public_key=)`, `delete(id)`, `attach(service_id, key_id)`, `detach(service_id, key_id)` |
| `client.webhooks` | Endpoints de webhook, entregas, envíos de prueba | `list()`, `create(url=, events=[…])`, `delete(id)`, `list_deliveries(id)`, `test(id)` |
| `client.affiliate` | Alta, seguimiento, pagos | `get()`, `enroll()`, `track_click(code=)`, `track_conversion(…)`, `list_payouts()`, `request_payout()` |
| `client.support` | Tickets, base de conocimiento, credenciales compartidas | `list_tickets()`, `create_ticket(…)`, `get_ticket(id)`, `add_message(…)`, `search_kb(q=)`, `share_credential(…)` |
| `client.admin` | Operaciones de staff + subespacios (abajo) | `list_accounts(…)`, `ban_account(…)`, `adjust_account_balance(…)`, `create_plan(…)`, `list_logs()` |

El espacio `admin` anida cuatro subespacios:

| Subespacio | Qué cubre | Métodos representativos |
|---|---|---|
| `client.admin.auth` | Autenticación de staff + suplantación de cuenta | `login(email=, password=, totp_code=)`, `refresh()`, `impersonate(account_id)` |
| `client.admin.staff` | Gestión de miembros del staff | `list()`, `create(email=, password=, name=, role=)` |
| `client.admin.tickets` | Cola de soporte entre cuentas | `list(status=)`, `get(id)`, `reply(id, body=)`, `note(id, body=)`, `assign(id, staff_id=)`, `close(id)` |
| `client.admin.fleet` | Clústeres y nodos del hipervisor | `list_clusters()`, `create_cluster(…)`, `discover_cluster(id)`, `list_nodes(id)`, `create_node(…)`, `sync_ips(…)` |

<details>
<summary><strong>Modelos tipados</strong> exportados desde <code>palmahost</code></summary>

`Money`, `Product`, `Plan`, `Location`, `User`, `Session`, `APIToken`,
`AccountProfile`, `TeamMember`, `ServiceGroup`, `Transaction`, `Invoice`,
`AutoTopup`, `GiftCard`, `Promotion`, `Instance`, `ServerStatus`, `IP`,
`FirewallRule`, `PrivateNetwork`, `Snapshot`, `Backup`, `MetricPoint`,
`CloudAlert`, `DdosProfile`, `DdosEvent`, `Key`, `Endpoint`, `Delivery`,
`Affiliate`, `AffiliatePayout`, `Ticket`, `TicketMessage`, `KBArticle`,
`SharedCredential`, `StaffMember`, `AccountRow`, `ServiceRow`, `StaffLog`,
`Cluster`, `Node`, `DiscoveredNode`, `Guest` — más los cuerpos de petición
`ProductInput`, `PlanInput`, `PromotionInput`, `ClusterInput`.

</details>

## ⚙️ Configuración

El cliente se configura mediante los argumentos de `Client(...)`:

| Argumento | Tipo | Por defecto | Propósito |
|---|---|---|---|
| `token` | `str` | *(obligatorio)* | Token Bearer — un token de API (`ph_live_…`) o un JWT de acceso. |
| `base_url` | `str` | `https://my.palmahost.sh/v1` | Raíz de la API, **incluyendo** la ruta de versión `/v1`. |
| `timeout` | `float` | `30.0` | Tiempo de espera por petición en segundos (en todas las fases). |
| `http_client` | `httpx.Client \| None` | `None` | Pasa un `httpx.Client` preconfigurado (transporte, proxies, límites). Cuando se indica, `timeout` se ignora para el transporte, pero `base_url` se sigue usando para construir las rutas de petición. |

```python
import httpx
from palmahost import Client

# Aporta tu propio httpx.Client (p. ej. transporte / proxy / límites a medida).
client = Client(
    token="ph_live_…",
    http_client=httpx.Client(
        base_url="https://my.palmahost.sh/v1",
        timeout=httpx.Timeout(10.0, connect=5.0),
    ),
)
```

> [!IMPORTANT]
> Cuando pasas `http_client`, ajusta su `base_url` al mismo valor que pasas como
> `base_url` del SDK — el SDK construye las rutas contra `base_url`, y el
> `base_url` del propio transporte es el que realmente las resuelve.

## 🔐 Autenticación

Cada petición envía `Authorization: Bearer <token>`. El token puede ser:

- un **token de API** (`ph_live_…`) — con ámbito de cuenta limitado a sus scopes; o
- un **JWT de acceso** obtenido de `client.auth.login(...)` / `client.admin.auth.login(...)`.

Los verbos de escritura (`POST`/`PUT`/`PATCH`/`DELETE`) incluyen automáticamente
una `Idempotency-Key` nueva (`uuid4`) para poder reintentarlos con seguridad.
Pasa `idempotency_key=` a cualquier método de escritura para fijarla tú:

```python
client.services.reboot("srv_01h…", idempotency_key="reboot-srv-01h-2026-05-30")
```

> [!NOTE]
> Los tokens de API nunca pueden gestionar tokens. `client.tokens.*` y los
> endpoints de sesión/passkey/TOTP de usuario en `client.auth` requieren una
> sesión de navegador/staff.

## 💥 Errores

Los fallos de la API (un cuerpo `{"error": …}` o una respuesta distinta de 2xx)
lanzan `PalmaHostError`:

```python
from palmahost import Client, PalmaHostError

with Client(token="ph_live_…") as client:
    try:
        client.services.get("srv_does_not_exist")
    except PalmaHostError as err:
        print(err)               # "<mensaje> (code=…) (status=404)"
        print(err.message)       # descripción legible
        print(err.code)          # p. ej. "NOT_FOUND" / "VALIDATION_ERROR"
        print(err.status_code)   # estado HTTP, p. ej. 404
        print(err.docs)          # URL de docs del código de error, si la hay
        print(err.details)       # objeto {"error": …} en bruto del cuerpo
```

La API reporta los fallos como `{"error": {"code", "message", "docs"}}`; esos
campos se mapean directamente sobre la excepción.

## 📄 Paginación

Los endpoints de listado que paginan aceptan `cursor=` y `limit=` y devuelven los
elementos directamente. El `meta` del sobre de respuesta lleva `cursor` /
`has_more` / `total`; recorre las páginas pasando el cursor anterior:

```python
from palmahost import Client

with Client(token="ph_live_…") as client:
    cursor = None
    all_services = []
    while True:
        page = client.services.list(limit=50, cursor=cursor)
        all_services.extend(page)
        # El siguiente cursor es el id del último elemento de esta página.
        if len(page) < 50:
            break
        cursor = page[-1]["id"]

    print(f"Recuperados {len(all_services)} servicios")
```

> [!TIP]
> Los endpoints binarios (p. ej. `client.billing.invoice_pdf(id)` y
> `client.network.export_firewall(id)`) devuelven `bytes` en bruto, no JSON —
> escríbelos directamente a un fichero.

## 🚪 Gestor de contexto

El `Client` posee un pool de conexiones de `httpx.Client`. Úsalo como gestor de
contexto para que el pool se cierre por ti — o llama a `client.close()`
explícitamente cuando lo hayas creado tú:

```python
from palmahost import Client

with Client(token="ph_live_…") as client:
    locations = client.catalog.list_locations()

# Equivalente sin el bloque `with`:
client = Client(token="ph_live_…")
try:
    locations = client.catalog.list_locations()
finally:
    client.close()
```

> [!NOTE]
> Cuando pasas tu propio `http_client`, el SDK **no** lo cierra — su ciclo de
> vida es tuyo.

## 🧱 Modelos tipados

El transporte devuelve JSON en bruto, ya desempaquetado (`dict`/`list`), por
velocidad y flexibilidad. Cuando quieras acceso por atributo y tipado estático,
hidrata un modelo con `from_dict()`; serialízalo de vuelta con `to_dict()` (que
descarta los `None`) o `dataclasses.asdict`:

```python
from palmahost import Client, Instance

with Client(token="ph_live_…") as client:
    raw = client.services.get("srv_01h…")     # dict
    service = Instance.from_dict(raw)          # dataclass tipado
    print(service.hostname, service.unit_price_locked_cents)
```

`from_dict()` es tolerante: ignora las claves desconocidas, así que tu código
sigue funcionando cuando la API añade campos. Los valores de dinero son enteros
en céntimos en los campos `*_cents`.

## 🧭 El monorepo de PalmaHost Cloud

Esta es una de las superficies de la plataforma PalmaHost Cloud. Explora el resto:

| Superficie | Qué es |
|---|---|
| [**Plataforma**](../../README.md) | Visión general + arquitectura de todo el monorepo |
| [API](../../api/README.md) | Backend en Go — la API `/v1` (fuente de la verdad) |
| [Panel web](../../web/README.md) | Panel de cliente en Next.js |
| [CLI](../../cli/README.md) | Herramienta de línea de comandos `ph` |
| [SDK de Go](../../sdks/go/README.md) · [SDK de JS/TS](../../sdks/js/README.md) · [SDK de Python](../../sdks/python/README.md) | Bibliotecas cliente oficiales |
| [Servidor MCP](../../mcp/README.md) | Servidor Model Context Protocol para agentes de IA |
| [Proveedor de Terraform](../../terraform/README.md) | Infraestructura como código |

<sub>© PalmaHost — Software propietario. Construido API-first.</sub>
