"""Thread-safe LRU + TTL in-memory cache with tag-based invalidation and telemetry."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class CacheStats:
    """Runtime hit/miss/eviction metrics for TTLLRUCache."""

    hits: int
    misses: int
    evictions: int
    expirations: int
    size: int
    hit_rate_pct: float


class TTLLRUCache:
    """Thread-safe bounded LRU cache with per-entry TTL and tag invalidation."""

    def __init__(self, max_entries: int = 1024, default_ttl_seconds: float = 300.0) -> None:
        self._max_entries = max(1, max_entries)
        self._default_ttl = default_ttl_seconds
        self._store: OrderedDict[str, tuple[Any, float, frozenset[str]]] = OrderedDict()
        self._tag_index: dict[str, set[str]] = {}
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expirations = 0

    def set(
        self,
        key: str,
        value: Any,
        *,
        ttl_seconds: float | None = None,
        tags: tuple[str, ...] = (),
        now: float | None = None,
    ) -> None:
        """Insert or update a cache entry with optional TTL and invalidation tags."""
        ts = now if now is not None else time.monotonic()
        ttl = self._default_ttl if ttl_seconds is None else ttl_seconds
        expires_at = ts + ttl if ttl > 0 else float("inf")
        tag_set = frozenset(tags)

        with self._lock:
            if key in self._store:
                self._remove_key_from_tags(key)
                self._store.move_to_end(key)
            elif len(self._store) >= self._max_entries:
                oldest_key, _ = self._store.popitem(last=False)
                self._remove_key_from_tags(oldest_key)
                self._evictions += 1

            self._store[key] = (value, expires_at, tag_set)
            for tag in tag_set:
                self._tag_index.setdefault(tag, set()).add(key)

    def get(self, key: str, *, now: float | None = None) -> Any | None:
        """Retrieve a cached value if present and unexpired, else None."""
        ts = now if now is not None else time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                self._misses += 1
                return None
            value, expires_at, _ = entry
            if ts >= expires_at:
                self._store.pop(key, None)
                self._remove_key_from_tags(key)
                self._expirations += 1
                self._misses += 1
                return None
            self._store.move_to_end(key)
            self._hits += 1
            return value

    def invalidate_tag(self, tag: str) -> int:
        """Evict all entries associated with `tag` and return evicted count."""
        with self._lock:
            keys = list(self._tag_index.pop(tag, set()))
            for k in keys:
                self._store.pop(k, None)
                self._remove_key_from_tags(k)
            return len(keys)

    def _remove_key_from_tags(self, key: str) -> None:
        for tag, keys in list(self._tag_index.items()):
            keys.discard(key)
            if not keys:
                self._tag_index.pop(tag, None)

    def stats(self) -> CacheStats:
        """Return cache telemetry."""
        with self._lock:
            total = self._hits + self._misses
            rate = round((self._hits / total) * 100.0, 2) if total > 0 else 0.0
            return CacheStats(
                hits=self._hits,
                misses=self._misses,
                evictions=self._evictions,
                expirations=self._expirations,
                size=len(self._store),
                hit_rate_pct=rate,
            )
