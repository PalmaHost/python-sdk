"""Exception types raised by the PalmaHost SDK."""

from __future__ import annotations

from typing import Any, Optional


class PalmaHostError(Exception):
    """Raised when the PalmaHost API returns an error response.

    The API reports failures as a JSON body of the shape::

        {"error": {"code": "...", "message": "...", "docs": "..."}}

    Attributes:
        message: Human-readable description of the failure.
        code: Machine-readable error code (e.g. ``VALIDATION_ERROR``), if
            provided by the API.
        status_code: HTTP status code of the response, if available.
        docs: URL to the documentation for this error code, if provided.
        details: The raw ``error`` object from the response body.
    """

    def __init__(
        self,
        message: str,
        *,
        code: Optional[str] = None,
        status_code: Optional[int] = None,
        docs: Optional[str] = None,
        details: Optional[Any] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.docs = docs
        self.details = details

    def __str__(self) -> str:
        parts = [self.message]
        if self.code:
            parts.append(f"(code={self.code})")
        if self.status_code is not None:
            parts.append(f"(status={self.status_code})")
        return " ".join(parts)
