"""Shared base class for resource namespaces."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing only, avoids import cycle
    from .._client import Client


class Resource:
    """Base class holding a back-reference to the owning :class:`Client`.

    Resource methods build paths *relative to the version base URL* (e.g.
    ``/services``); the ``/v1`` prefix is already part of ``base_url``.
    """

    def __init__(self, client: "Client") -> None:
        self._client = client
