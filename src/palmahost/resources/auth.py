"""Authentication endpoints — /v1/auth (sessions, password, TOTP, passkeys)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ._base import Resource

JSON = Dict[str, Any]


class AuthResource(Resource):
    """Registration, login/session lifecycle, password, TOTP and passkeys."""

    # -- registration / login -------------------------------------------

    def register(
        self,
        *,
        email: str,
        password: str,
        name: str,
        company_name: Optional[str] = None,
        language: Optional[str] = None,
    ) -> JSON:
        """POST /v1/auth/register"""
        body: JSON = {"email": email, "password": password, "name": name}
        if company_name is not None:
            body["company_name"] = company_name
        if language is not None:
            body["language"] = language
        return self._client._request("POST", "/auth/register", json=body)

    def login(
        self,
        *,
        email: str,
        password: str,
        totp_code: Optional[str] = None,
    ) -> JSON:
        """POST /v1/auth/login -> {access_token, session_id}"""
        body: JSON = {"email": email, "password": password}
        if totp_code is not None:
            body["totp_code"] = totp_code
        return self._client._request("POST", "/auth/login", json=body)

    def logout(self) -> JSON:
        """POST /v1/auth/logout"""
        return self._client._request("POST", "/auth/logout")

    def refresh(self, *, refresh_token: Optional[str] = None) -> JSON:
        """POST /v1/auth/refresh -> {access_token, session_id}"""
        body: JSON = {}
        if refresh_token is not None:
            body["refresh_token"] = refresh_token
        return self._client._request("POST", "/auth/refresh", json=body)

    def verify_email(self, *, token: str) -> JSON:
        """POST /v1/auth/verify-email"""
        return self._client._request(
            "POST", "/auth/verify-email", json={"token": token}
        )

    # -- password --------------------------------------------------------

    def password_reset_request(self, *, email: str) -> JSON:
        """POST /v1/auth/password/reset-request"""
        return self._client._request(
            "POST", "/auth/password/reset-request", json={"email": email}
        )

    def password_reset(self, *, token: str, new_password: str) -> JSON:
        """POST /v1/auth/password/reset"""
        return self._client._request(
            "POST",
            "/auth/password/reset",
            json={"token": token, "new_password": new_password},
        )

    def password_change(self, *, current_password: str, new_password: str) -> JSON:
        """POST /v1/auth/password/change (user)"""
        return self._client._request(
            "POST",
            "/auth/password/change",
            json={
                "current_password": current_password,
                "new_password": new_password,
            },
        )

    # -- sessions --------------------------------------------------------

    def list_sessions(self) -> List[JSON]:
        """GET /v1/auth/sessions (user)"""
        return self._client._request("GET", "/auth/sessions")

    def revoke_session(self, session_id: str) -> None:
        """DELETE /v1/auth/sessions/{id} (user) -> 204"""
        return self._client._request("DELETE", f"/auth/sessions/{session_id}")

    # -- TOTP ------------------------------------------------------------

    def totp_enroll(self) -> JSON:
        """POST /v1/auth/totp/enroll (user) -> {secret, provisioning_uri}"""
        return self._client._request("POST", "/auth/totp/enroll")

    def totp_confirm(self, *, code: str) -> JSON:
        """POST /v1/auth/totp/confirm (user)"""
        return self._client._request(
            "POST", "/auth/totp/confirm", json={"code": code}
        )

    # -- passkeys (WebAuthn) --------------------------------------------

    def passkey_login_begin(self, *, email: str) -> JSON:
        """POST /v1/auth/passkey/login/begin -> {session_id, options}"""
        return self._client._request(
            "POST", "/auth/passkey/login/begin", json={"email": email}
        )

    def passkey_login_finish(self, *, session_id: str, assertion: Any) -> JSON:
        """POST /v1/auth/passkey/login/finish -> {access_token, session_id}"""
        return self._client._request(
            "POST",
            "/auth/passkey/login/finish",
            json={"session_id": session_id, "assertion": assertion},
        )

    def passkey_register_begin(self) -> JSON:
        """POST /v1/auth/passkey/register/begin (user) -> {session_id, options}"""
        return self._client._request("POST", "/auth/passkey/register/begin")

    def passkey_register_finish(
        self, *, session_id: str, credential: Any, name: Optional[str] = None
    ) -> JSON:
        """POST /v1/auth/passkey/register/finish (user)"""
        body: JSON = {"session_id": session_id, "credential": credential}
        if name is not None:
            body["name"] = name
        return self._client._request(
            "POST", "/auth/passkey/register/finish", json=body
        )
