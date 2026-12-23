"""Tamper-evident SHA-256 hash-chained audit log and integrity verifier."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.models.enums import AuditAction


@dataclass
class TamperEvidentAuditEntry:
    """Immutable-hash-chained audit log record."""

    sequence: int
    actor_id: str
    action: AuditAction
    entity_type: str
    entity_id: str
    tenant_id: str
    prev_hash: str
    entry_hash: str
    metadata: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: generate_id("aud"))
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class AuditChainService:
    """Maintains a cryptographic SHA-256 hash chain of auditable platform events."""

    GENESIS_HASH: str = "0" * 64

    def __init__(self) -> None:
        self._entries: list[TamperEvidentAuditEntry] = []

    @staticmethod
    def _compute_hash(
        *,
        sequence: int,
        actor_id: str,
        action: AuditAction,
        entity_type: str,
        entity_id: str,
        tenant_id: str,
        metadata: dict[str, Any],
        timestamp_iso: str,
        prev_hash: str,
    ) -> str:
        canonical = json.dumps(
            {
                "sequence": sequence,
                "actor_id": actor_id,
                "action": action.value,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "tenant_id": tenant_id,
                "metadata": metadata,
                "timestamp": timestamp_iso,
                "prev_hash": prev_hash,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def record(
        self,
        *,
        actor_id: str,
        action: AuditAction,
        entity_type: str,
        entity_id: str,
        tenant_id: str = "default",
        metadata: dict[str, Any] | None = None,
    ) -> TamperEvidentAuditEntry:
        """Append a new hash-chained audit entry."""
        seq = len(self._entries) + 1
        prev_hash = self._entries[-1].entry_hash if self._entries else self.GENESIS_HASH
        ts = datetime.now(timezone.utc)
        meta = metadata or {}
        entry_hash = self._compute_hash(
            sequence=seq,
            actor_id=actor_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            tenant_id=tenant_id,
            metadata=meta,
            timestamp_iso=ts.isoformat(),
            prev_hash=prev_hash,
        )
        entry = TamperEvidentAuditEntry(
            sequence=seq,
            actor_id=actor_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            tenant_id=tenant_id,
            prev_hash=prev_hash,
            entry_hash=entry_hash,
            metadata=meta,
            timestamp=ts,
        )
        self._entries.append(entry)
        return entry

    def verify_integrity(self) -> tuple[bool, int | None]:
        """Verify every link in the hash chain; returns (is_valid, first_corrupt_sequence)."""
        expected_prev = self.GENESIS_HASH
        for idx, entry in enumerate(self._entries, start=1):
            if entry.sequence != idx or entry.prev_hash != expected_prev:
                return False, entry.sequence
            recomputed = self._compute_hash(
                sequence=entry.sequence,
                actor_id=entry.actor_id,
                action=entry.action,
                entity_type=entry.entity_type,
                entity_id=entry.entity_id,
                tenant_id=entry.tenant_id,
                metadata=entry.metadata,
                timestamp_iso=entry.timestamp.isoformat(),
                prev_hash=entry.prev_hash,
            )
            if recomputed != entry.entry_hash:
                return False, entry.sequence
            expected_prev = entry.entry_hash
        return True, None

    def query(
        self,
        *,
        tenant_id: str | None = None,
        entity_type: str | None = None,
        actor_id: str | None = None,
        action: AuditAction | None = None,
    ) -> list[TamperEvidentAuditEntry]:
        """Filter audit entries by tenant, entity_type, actor, or action."""
        results = self._entries
        if tenant_id:
            results = [e for e in results if e.tenant_id == tenant_id]
        if entity_type:
            results = [e for e in results if e.entity_type == entity_type]
        if actor_id:
            results = [e for e in results if e.actor_id == actor_id]
        if action:
            results = [e for e in results if e.action == action]
        return list(results)
