"""
Pluggable Caching Layer for django-generic-graphql.

Supports:
1. NoOpCacheBackend (default: caching disabled).
2. DjangoCacheBackend (uses Django's native async cache interface django.core.cache).
3. Custom Cache Backends (e.g. Valkey / Redis with custom key hashing and invalidation sets).
"""

import hashlib
import json
import logging
from typing import Any, Dict, List, Optional, Tuple, Type
from django.db import models

try:
    from django.core.cache import caches
except ImportError:
    caches = None

try:
    from django.conf import settings
except ImportError:
    settings = None

logger = logging.getLogger(__name__)


class BaseCacheBackend:
    """Abstract base class for django-generic-graphql cache backends."""

    def is_enabled(self) -> bool:
        """Returns True if caching is active."""
        return False

    def build_list_cache_key(
        self,
        model_cls: Type[models.Model],
        filters_data: Optional[Dict[str, Any]] = None,
        search_term: Optional[str] = None,
        search_fields: Optional[List[str]] = None,
        order_by: Optional[Any] = None,
        offset: int = 0,
        limit: int = 10,
        select_paths: Optional[List[str]] = None,
        **kwargs
    ) -> Tuple[Any, Any, Any, Any]:
        """Returns (payload_key, meta_key, tracking_set_key, metadata)."""
        return None, None, None, None

    async def aget_cached_list(self, payload_key: Any) -> Optional[Dict[str, Any]]:
        """Asynchronously retrieves cached list payload."""
        return None

    async def aset_cached_list(
        self,
        payload_key: Any,
        meta_key: Any,
        tracking_set_key: Any,
        result_dict: Dict[str, Any],
        metadata: Any
    ) -> None:
        """Asynchronously stores list payload and metadata in cache."""
        pass

    async def ainvalidate_model(self, model_cls: Type[models.Model]) -> None:
        """Asynchronously invalidates all cache entries for the specified model."""
        pass


class NoOpCacheBackend(BaseCacheBackend):
    """Default no-op cache backend. Disables caching completely with zero overhead."""
    pass


class DjangoCacheBackend(BaseCacheBackend):
    """
    Cache backend utilizing Django's native asynchronous cache interface
    (django.core.cache.caches with aget, aset, and adelete).
    """

    def __init__(self, cache_name: str = "default", ttl: int = 3600, key_prefix: str = "generic_graphql"):
        self.cache_name = cache_name
        self.ttl = ttl
        self.key_prefix = key_prefix

    def is_enabled(self) -> bool:
        return caches is not None

    def _get_cache(self):
        return caches[self.cache_name]

    def build_list_cache_key(
        self,
        model_cls: Type[models.Model],
        filters_data: Optional[Dict[str, Any]] = None,
        search_term: Optional[str] = None,
        search_fields: Optional[List[str]] = None,
        order_by: Optional[Any] = None,
        offset: int = 0,
        limit: int = 10,
        select_paths: Optional[List[str]] = None,
        **kwargs
    ) -> Tuple[str, str, str, Dict[str, Any]]:
        app_label = model_cls._meta.app_label
        model_name = model_cls.__name__

        query_payload = {
            "filters": filters_data,
            "search": search_term,
            "search_fields": sorted(search_fields) if search_fields else None,
            "order_by": order_by,
            "offset": offset,
            "limit": limit,
            "select_paths": sorted(select_paths) if select_paths else None,
        }
        raw_repr = json.dumps(query_payload, sort_keys=True, default=str)
        query_hash = hashlib.sha256(raw_repr.encode("utf-8")).hexdigest()[:16]

        payload_key = f"{self.key_prefix}:{app_label}:{model_name}:list:{query_hash}"
        meta_key = f"{payload_key}:meta"
        tracking_key = f"{self.key_prefix}:keys:{app_label}:{model_name}"

        metadata = {
            "model": f"{app_label}.{model_name}",
            "query": query_payload,
        }
        return payload_key, meta_key, tracking_key, metadata

    async def aget_cached_list(self, payload_key: Any) -> Optional[Dict[str, Any]]:
        try:
            cache = self._get_cache()
            return await cache.aget(payload_key)
        except Exception as exc:
            logger.debug("DjangoCacheBackend aget error: %s", exc)
            return None

    async def aset_cached_list(
        self,
        payload_key: Any,
        meta_key: Any,
        tracking_set_key: Any,
        result_dict: Dict[str, Any],
        metadata: Any
    ) -> None:
        try:
            cache = self._get_cache()
            await cache.aset(payload_key, result_dict, timeout=self.ttl)
        except Exception as exc:
            logger.debug("DjangoCacheBackend aset error: %s", exc)

    async def ainvalidate_model(self, model_cls: Type[models.Model]) -> None:
        # Note: Standard Django cache doesn't support pattern/tag invalidation by default
        # Unless a cache like django-redis or custom tracking backend is used.
        pass


_ACTIVE_CACHE_BACKEND: Optional[BaseCacheBackend] = None


def get_cache_backend() -> BaseCacheBackend:
    """Returns the globally active cache backend."""
    global _ACTIVE_CACHE_BACKEND
    if _ACTIVE_CACHE_BACKEND is not None:
        return _ACTIVE_CACHE_BACKEND

    # Check Django settings for custom backend configuration
    if settings is not None:
        backend_setting = getattr(settings, "DJANGO_GENERIC_GRAPHQL_CACHE_BACKEND", None)
        if backend_setting is not None:
            if isinstance(backend_setting, BaseCacheBackend):
                _ACTIVE_CACHE_BACKEND = backend_setting
                return _ACTIVE_CACHE_BACKEND
            if callable(backend_setting):
                _ACTIVE_CACHE_BACKEND = backend_setting()
                return _ACTIVE_CACHE_BACKEND

    _ACTIVE_CACHE_BACKEND = NoOpCacheBackend()
    return _ACTIVE_CACHE_BACKEND


def set_cache_backend(backend: BaseCacheBackend) -> None:
    """Registers a custom cache backend globally."""
    global _ACTIVE_CACHE_BACKEND
    _ACTIVE_CACHE_BACKEND = backend


# ---------------------------------------------------------------------------
# Module-level delegates used by async_db_operations
# ---------------------------------------------------------------------------

def is_cache_enabled() -> bool:
    return get_cache_backend().is_enabled()


def build_list_cache_key(*args, **kwargs) -> Tuple[Any, Any, Any, Any]:
    return get_cache_backend().build_list_cache_key(*args, **kwargs)


async def aget_cached_list(payload_key: Any) -> Optional[Dict[str, Any]]:
    return await get_cache_backend().aget_cached_list(payload_key)


async def aset_cached_list(*args, **kwargs) -> None:
    await get_cache_backend().aset_cached_list(*args, **kwargs)


async def ainvalidate_model(model_cls: Type[models.Model]) -> None:
    await get_cache_backend().ainvalidate_model(model_cls)

