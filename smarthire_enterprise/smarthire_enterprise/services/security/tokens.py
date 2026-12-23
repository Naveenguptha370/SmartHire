"""JWT HS256 token issuance, verification, refresh rotation, and revocation blacklist."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import jwt

from smarthire_enterprise.core.exceptions import AuthenticationError


@dataclass(frozen=True, slots=True)
class TokenPair:
    """Issued access and refresh JWT pair."""

    access_token: str
    refresh_token: str
    expires_in_seconds: int
    token_type: str = "bearer"


@dataclass(frozen=True, slots=True)
class TokenClaims:
    """Verified JWT payload claims."""

    user_id: str
    role: str
    tenant_id: str
    token_type: str
    jti: str
    expires_at: datetime


class TokenService:
    """Issues, verifies, rotates, and revokes HS256 JWT tokens."""

    def __init__(
        self,
        secret_key: str,
        *,
        algorithm: str = "HS256",
        access_ttl_minutes: int = 30,
        refresh_ttl_days: int = 7,
    ) -> None:
        self._secret = secret_key
        self._algorithm = algorithm
        self._access_ttl = timedelta(minutes=access_ttl_minutes)
        self._refresh_ttl = timedelta(days=refresh_ttl_days)
        self._revoked_jtis: set[str] = set()
        self._used_refresh_jtis: set[str] = set()

    def _encode(
        self,
        *,
        user_id: str,
        role: str,
        tenant_id: str,
        token_type: str,
        ttl: timedelta,
    ) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": user_id,
            "role": role,
            "tenant_id": tenant_id,
            "typ": token_type,
            "jti": uuid.uuid4().hex,
            "iat": int(now.timestamp()),
            "exp": int((now + ttl).timestamp()),
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def issue_token_pair(
        self,
        *,
        user_id: str,
        role: str,
        tenant_id: str = "default",
    ) -> TokenPair:
        """Issue a new access + refresh token pair."""
        access = self._encode(
            user_id=user_id,
            role=role,
            tenant_id=tenant_id,
            token_type="access",
            ttl=self._access_ttl,
        )
        refresh = self._encode(
            user_id=user_id,
            role=role,
            tenant_id=tenant_id,
            token_type="refresh",
            ttl=self._refresh_ttl,
        )
        return TokenPair(
            access_token=access,
            refresh_token=refresh,
            expires_in_seconds=int(self._access_ttl.total_seconds()),
        )

    def verify_token(self, token: str, *, expected_type: str = "access") -> TokenClaims:
        """Decode and validate a JWT token, checking signature, expiry, type, and revocation."""
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except jwt.ExpiredSignatureError as exc:
            raise AuthenticationError("Token has expired") from exc
        except jwt.InvalidTokenError as exc:
            raise AuthenticationError("Invalid authentication token") from exc

        jti = str(payload.get("jti", ""))
        if jti in self._revoked_jtis:
            raise AuthenticationError("Token has been revoked")
        if payload.get("typ") != expected_type:
            raise AuthenticationError(f"Expected {expected_type} token")

        return TokenClaims(
            user_id=str(payload["sub"]),
            role=str(payload.get("role", "CANDIDATE")),
            tenant_id=str(payload.get("tenant_id", "default")),
            token_type=str(payload["typ"]),
            jti=jti,
            expires_at=datetime.fromtimestamp(int(payload["exp"]), tz=timezone.utc),
        )

    def revoke_token(self, token: str) -> None:
        """Revoke a token by adding its JTI to the blacklist."""
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[self._algorithm],
                options={"verify_exp": False},
            )
            if "jti" in payload:
                self._revoked_jtis.add(str(payload["jti"]))
        except jwt.InvalidTokenError as exc:
            raise AuthenticationError("Cannot revoke invalid token") from exc

    def rotate_refresh_token(self, refresh_token: str) -> TokenPair:
        """Rotate a refresh token, invalidating the old JTI and guarding against replay."""
        claims = self.verify_token(refresh_token, expected_type="refresh")
        if claims.jti in self._used_refresh_jtis:
            self._revoked_jtis.add(claims.jti)
            raise AuthenticationError("Refresh token reuse detected; session invalidated")
        self._used_refresh_jtis.add(claims.jti)
        self._revoked_jtis.add(claims.jti)
        return self.issue_token_pair(
            user_id=claims.user_id,
            role=claims.role,
            tenant_id=claims.tenant_id,
        )
