"""Unit tests for TTLLRUCache."""

from __future__ import annotations

from smarthire_enterprise.db.cache import TTLLRUCache


def test_ttl_lru_cache_eviction_expiration_and_tags() -> None:
    cache = TTLLRUCache(max_entries=2, default_ttl_seconds=10.0)
    cache.set("k1", "v1", tags=("job:1",), now=0.0)
    cache.set("k2", "v2", tags=("job:1", "tenant:a"), now=0.0)
    assert cache.get("k1", now=1.0) == "v1"  # k1 becomes MRU

    cache.set("k3", "v3", now=1.0)  # evicts k2 (LRU)
    assert cache.get("k2", now=1.0) is None
    assert cache.get("k1", now=12.0) is None  # expired after 10s

    evicted = cache.invalidate_tag("job:1")
    assert evicted == 0  # already evicted/expired
    cache.set("k4", "v4", tags=("job:2",), now=12.0)
    assert cache.invalidate_tag("job:2") == 1
    assert cache.stats().evictions == 1
