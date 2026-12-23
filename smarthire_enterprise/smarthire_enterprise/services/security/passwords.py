"""Password policy validation, bcrypt hashing, and brute-force lockout protection."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

import bcrypt

from smarthire_enterprise.core.exceptions import AuthenticationError, ValidationError


@dataclass(frozen=True, slots=True)
class PasswordPolicyResult:
    """Result of password strength and policy validation."""

    is_valid: bool
    entropy_bits: float
    violations: tuple[str, ...]


class PasswordPolicyValidator:
    """Enforces enterprise password complexity and common-password rules."""

    COMMON_PASSWORDS: frozenset[str] = frozenset(
        {
            "password", "12345678", "qwerty123", "admin123", "letmein",
            "welcome1", "password123", "iloveyou", "changeme", "smarthire",
        }
    )

    def __init__(self, min_length: int = 8) -> None:
        self._min_length = min_length

    @staticmethod
    def estimate_entropy_bits(password: str) -> float:
        """Estimate Shannon-like character-pool entropy in bits."""
        if not password:
            return 0.0
        pool = 0
        if re.search(r"[a-z]", password):
            pool += 26
        if re.search(r"[A-Z]", password):
            pool += 26
        if re.search(r"\d", password):
            pool += 10
        if re.search(r"[^A-Za-z0-9]", password):
            pool += 32
        return round(len(password) * math.log2(max(1, pool)), 2)

    def validate(self, password: str, *, email: str = "") -> PasswordPolicyResult:
        """Validate password against complexity, blocklist, and email-similarity rules."""
        violations: list[str] = []
        if len(password) < self._min_length:
            violations.append(f"Password must be at least {self._min_length} characters long.")
        if not re.search(r"[A-Z]", password):
            violations.append("Password must include at least one uppercase letter.")
        if not re.search(r"[a-z]", password):
            violations.append("Password must include at least one lowercase letter.")
        if not re.search(r"\d", password):
            violations.append("Password must include at least one digit.")
        if not re.search(r"[^A-Za-z0-9]", password):
            violations.append("Password must include at least one special character.")
        if password.strip().lower() in self.COMMON_PASSWORDS:
            violations.append("Password is too common and easily guessed.")
        if email:
            local = email.split("@")[0].lower()
            if len(local) >= 4 and local in password.lower():
                violations.append("Password cannot contain your email username.")

        entropy = self.estimate_entropy_bits(password)
        return PasswordPolicyResult(
            is_valid=len(violations) == 0,
            entropy_bits=entropy,
            violations=tuple(violations),
        )


class PasswordService:
    """Hashes and verifies passwords using bcrypt with configurable work factor."""

    def __init__(self, rounds: int = 10, validator: PasswordPolicyValidator | None = None) -> None:
        self._rounds = rounds
        self._validator = validator or PasswordPolicyValidator()
        self._failed_attempts: dict[str, int] = {}

    def hash_password(self, plain_password: str, *, email: str = "", enforce_policy: bool = True) -> str:
        """Validate (optionally) and hash a plaintext password with bcrypt."""
        if enforce_policy:
            res = self._validator.validate(plain_password, email=email)
            if not res.is_valid:
                raise ValidationError("; ".join(res.violations))
        salt = bcrypt.gensalt(rounds=self._rounds)
        return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, password_hash: str) -> bool:
        """Verify plaintext password against stored bcrypt hash."""
        if not plain_password or not password_hash:
            return False
        try:
            return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
        except ValueError:
            return False

    def authenticate_with_lockout(
        self,
        identifier: str,
        plain_password: str,
        password_hash: str,
        *,
        max_attempts: int = 5,
    ) -> bool:
        """Verify password while enforcing failed-attempt account lockout."""
        attempts = self._failed_attempts.get(identifier, 0)
        if attempts >= max_attempts:
            raise AuthenticationError("Account temporarily locked due to too many failed login attempts")
        if self.verify_password(plain_password, password_hash):
            self._failed_attempts.pop(identifier, None)
            return True
        self._failed_attempts[identifier] = attempts + 1
        return False
