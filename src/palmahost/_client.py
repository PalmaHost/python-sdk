"""Core synchronous HTTP client for the PalmaHost API.

The :class:`Client` owns an :class:`httpx.Client`, performs Bearer
authentication, auto-generates ``Idempotency-Key`` headers on write verbs,
unwraps the ``{"data": ...}`` success envelope, and raises
:class:`~palmahost.errors.PalmaHostError` on ``{"error": ...}`` bodies.

Endpoints are grouped onto resource namespaces exactly like the ``/v1`` API
surface, e.g. ``client.services.list()`` or ``client.billing.balance()``.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional, Tuple

import httpx

from .errors import PalmaHostError
from .resources import (
    AccountResource,
    AdminResource,
    AffiliateResource,
    AuthResource,
    BillingResource,
    CatalogResource,
    DdosResource,
    MonitoringResource,
    NetworkResource,
    ServicesResource,
    SnapshotsResource,
    SSHKeysResource,
    SupportResource,
    TokensResource,
    WebhooksResource,
)

JSON = Dict[str, Any]

DEFAULT_BASE_URL = "https://my.palmahost.sh/v1"

#: HTTP verbs that get an auto-generated Idempotency-Key when one is not given.
_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


class Client:
    """Synchronous client for the PalmaHost ``/v1`` API.

    Args:
        token: Bearer token (API token ``ph_live_...`` or an access JWT).
        base_url: Root URL including the version path. Defaults to
            ``https://my.palmahost.sh/v1``.
        timeout: Request timeout in seconds (applies to all phases).
        http_client: Optional pre-configured :class:`httpx.Client` to use
            instead of creating one (advanced; ``base_url``/``timeout`` are
            then ignored for transport, but ``base_url`` is still used to build
            request paths).

    Example:
        >>> from palmahost import Client
        >>> with Client(token="ph_live_...") as client:
        ...     services = client.services.list()
        ...     bal = client.billing.balance()
    """

    def __init__(
        self,
        token: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self._token = token
        if http_client is not None:
            self._http = http_client
            self._owns_http = False
        else:
            self._http = httpx.Client(base_url=self.base_url, timeout=timeout)
            self._owns_http = True

        # Resource namespaces (grouped exactly like the API surface).
        self.catalog = CatalogResource(self)
        self.auth = AuthResource(self)
        self.tokens = TokensResource(self)
        self.account = AccountResource(self)
        self.billing = BillingResource(self)
        self.services = ServicesResource(self)
        self.network = NetworkResource(self)
        self.snapshots = SnapshotsResource(self)
        self.monitoring = MonitoringResource(self)
        self.ddos = DdosResource(self)
        self.ssh_keys = SSHKeysResource(self)
        self.webhooks = WebhooksResource(self)
        self.affiliate = AffiliateResource(self)
        self.support = SupportResource(self)
        self.admin = AdminResource(self)

    # -- context manager -------------------------------------------------

    def __enter__(self) -> "Client":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTP connection pool (if owned by us)."""
        if self._owns_http:
            self._http.close()

    # -- headers ---------------------------------------------------------

    def _headers(
        self,
        method: str,
        idempotency_key: Optional[str],
        *,
        extra: Optional[Dict[str, str]] = None,
    ) -> Dict[str, str]:
        headers: Dict[str, str] = {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/json",
        }
        if method.upper() in _WRITE_VERBS:
            headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
        if extra:
            headers.update(extra)
        return headers

    # -- core transport --------------------------------------------------

    def _request(
        self,
        method: str,
        path: str,
        *,
        json: Optional[Any] = None,
        params: Optional[JSON] = None,
        idempotency_key: Optional[str] = None,
    ) -> Any:
        """Send an authenticated request and unwrap the ``{data}`` envelope.

        Sets ``Authorization: Bearer`` on every request and an
        ``Idempotency-Key`` on write verbs (auto-generated as a uuid4 when not
        provided). On an ``{error}`` body or a non-2xx response, raises
        :class:`PalmaHostError`. ``204 No Content`` responses return ``None``.

        Returns:
            The contents of the ``data`` field (object or list), or the raw
            body when there is no envelope.
        """
        response = self._http.request(
            method,
            path,
            params=_clean_params(params),
            json=json,
            headers=self._headers(method, idempotency_key),
        )

        if response.status_code == 204 or not response.content:
            self._raise_for_status(response, method, path, body=None)
            return None

        body: Any
        try:
            body = response.json()
        except ValueError:
            body = None

        if isinstance(body, dict) and body.get("error"):
            self._raise_from_error(body["error"], response.status_code)

        self._raise_for_status(response, method, path, body=body)

        if isinstance(body, dict) and "data" in body:
            return body["data"]
        return body

    def _request_list(
        self,
        method: str,
        path: str,
        *,
        params: Optional[JSON] = None,
        json: Optional[Any] = None,
        idempotency_key: Optional[str] = None,
    ) -> Tuple[List[Any], JSON]:
        """Like :meth:`_request` but also returns the list ``meta`` envelope.

        Returns a ``(data, meta)`` tuple where ``meta`` carries pagination
        info (``cursor``, ``has_more``, ``total``) when present, else ``{}``.
        Useful for cursor pagination over list endpoints.
        """
        response = self._http.request(
            method,
            path,
            params=_clean_params(params),
            json=json,
            headers=self._headers(method, idempotency_key),
        )
        body: Any
        try:
            body = response.json()
        except ValueError:
            body = None
        if isinstance(body, dict) and body.get("error"):
            self._raise_from_error(body["error"], response.status_code)
        self._raise_for_status(response, method, path, body=body)
        if isinstance(body, dict):
            data = body.get("data") or []
            meta = body.get("meta") or {}
            return list(data), dict(meta)
        return (list(body) if isinstance(body, list) else []), {}

    def _request_raw(
        self,
        method: str,
        path: str,
        *,
        params: Optional[JSON] = None,
        idempotency_key: Optional[str] = None,
    ) -> bytes:
        """Send an authenticated request and return the raw response bytes.

        Used for binary/attachment endpoints (e.g. invoice PDFs, firewall
        ruleset exports) that do not use the JSON ``{data}`` envelope.
        """
        response = self._http.request(
            method,
            path,
            params=_clean_params(params),
            headers=self._headers(method, idempotency_key),
        )
        if response.is_error:
            try:
                body = response.json()
            except ValueError:
                body = None
            if isinstance(body, dict) and body.get("error"):
                self._raise_from_error(body["error"], response.status_code)
            raise PalmaHostError(
                f"Request to {method} {path} failed",
                status_code=response.status_code,
                details=body,
            )
        return response.content

    # -- errors ----------------------------------------------------------

    def _raise_for_status(
        self,
        response: httpx.Response,
        method: str,
        path: str,
        *,
        body: Any,
    ) -> None:
        if response.is_error:
            raise PalmaHostError(
                f"Request to {method} {path} failed",
                status_code=response.status_code,
                details=body,
            )

    @staticmethod
    def _raise_from_error(error: Any, status_code: int) -> None:
        """Build and raise a :class:`PalmaHostError` from an ``{error}`` body."""
        if isinstance(error, dict):
            message = error.get("message") or "PalmaHost API error"
            code = error.get("code")
            docs = error.get("docs")
        else:
            message = str(error)
            code = None
            docs = None
        raise PalmaHostError(
            message,
            code=code,
            status_code=status_code,
            docs=docs,
            details=error,
        )


def _clean_params(params: Optional[JSON]) -> Optional[JSON]:
    """Drop ``None`` query-parameter values so they are omitted from the URL."""
    if not params:
        return None
    return {k: v for k, v in params.items() if v is not None}
