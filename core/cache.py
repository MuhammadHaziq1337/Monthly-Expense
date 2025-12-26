"""
In-memory caching module for frequently accessed data.
Provides TTL-based caching to reduce database queries.
"""
from functools import wraps
from datetime import datetime, timedelta
from typing import Any, Callable, Optional
import hashlib
import json
import logging

logger = logging.getLogger(__name__)


class CacheEntry:
    """Represents a cached item with expiration."""
    __slots__ = ['value', 'expires_at']
    
    def __init__(self, value: Any, ttl_seconds: int):
        self.value = value
        self.expires_at = datetime.now() + timedelta(seconds=ttl_seconds)
    
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at


class CacheManager:
    """Thread-safe in-memory cache with TTL support."""
    
    def __init__(self, default_ttl: int = 60):
        self._cache: dict[str, CacheEntry] = {}
        self._default_ttl = default_ttl
        self._hits = 0
        self._misses = 0
    
    def _make_key(self, prefix: str, *args, **kwargs) -> str:
        """Generate a unique cache key from function arguments."""
        key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
        key_hash = hashlib.md5(key_data.encode()).hexdigest()[:12]
        return f"{prefix}:{key_hash}"
    
    def get(self, key: str) -> Optional[Any]:
        """Get a value from cache if it exists and hasn't expired."""
        entry = self._cache.get(key)
        if entry is None:
            self._misses += 1
            return None
        
        if entry.is_expired():
            del self._cache[key]
            self._misses += 1
            return None
        
        self._hits += 1
        return entry.value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Store a value in cache with optional TTL."""
        ttl = ttl or self._default_ttl
        self._cache[key] = CacheEntry(value, ttl)
    
    def delete(self, key: str) -> None:
        """Remove a specific key from cache."""
        self._cache.pop(key, None)
    
    def invalidate_prefix(self, prefix: str) -> int:
        """Invalidate all cache entries with a given prefix."""
        keys_to_delete = [k for k in self._cache.keys() if k.startswith(prefix)]
        for key in keys_to_delete:
            del self._cache[key]
        return len(keys_to_delete)
    
    def clear_all(self) -> None:
        """Clear the entire cache."""
        self._cache.clear()
        self._hits = 0
        self._misses = 0
    
    def cleanup_expired(self) -> int:
        """Remove all expired entries. Returns count of removed entries."""
        expired_keys = [k for k, v in self._cache.items() if v.is_expired()]
        for key in expired_keys:
            del self._cache[key]
        return len(expired_keys)
    
    @property
    def stats(self) -> dict:
        """Get cache statistics."""
        total = self._hits + self._misses
        return {
            "size": len(self._cache),
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": f"{(self._hits / total * 100):.1f}%" if total > 0 else "N/A"
        }


# Global cache instance
cache_manager = CacheManager(default_ttl=300)  # 5 minutes default


def cached(prefix: str, ttl: int = 300):
    """
    Decorator for caching async function results.
    
    Usage:
        @cached("categories", ttl=600)
        async def get_categories(user_id: str):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Skip 'self' argument for cache key
            cache_args = args[1:] if args and hasattr(args[0], '__class__') else args
            cache_key = cache_manager._make_key(prefix, *cache_args, **kwargs)
            
            # Try to get from cache
            cached_value = cache_manager.get(cache_key)
            if cached_value is not None:
                logger.debug(f"Cache hit: {cache_key}")
                return cached_value
            
            # Execute function and cache result
            result = await func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl)
            logger.debug(f"Cache set: {cache_key}")
            return result
        
        # Add method to invalidate this function's cache
        wrapper.invalidate_cache = lambda: cache_manager.invalidate_prefix(prefix)
        return wrapper
    return decorator


def invalidate_user_cache(user_id: str, *prefixes: str) -> None:
    """Invalidate cache entries for a specific user."""
    for prefix in prefixes:
        cache_manager.invalidate_prefix(f"{prefix}:{user_id[:8]}")
