"""
django-generic-graphql: Automated, config-driven Asynchronous GraphQL Engine for Django.
Powered by Strawberry GraphQL and an isolated, thread-safe db_operations service layer.
"""

from .builder import (
    generate_generic_async_graphql,
    generate_generic_schema,
    generate_generic_async_types,
)
from .cache import (
    BaseCacheBackend,
    NoOpCacheBackend,
    DjangoCacheBackend,
    set_cache_backend,
    get_cache_backend,
)
from .async_db_operations import (
    async_fetch_list,
    async_get_record,
    async_count_records,
    async_check_exists,
    async_create_record,
    async_update_record,
    async_partial_update_record,
    async_delete_record,
    parse_nested_filters,
)
from .sync_db_operations import (
    sync_create_record,
    sync_update_record,
    sync_partial_update_record,
    sync_delete_record,
)
from .type_factory import DeletePayload

__version__ = "0.1.0"

__all__ = [
    "generate_generic_async_graphql",
    "generate_generic_schema",
    "generate_generic_async_types",
    "BaseCacheBackend",
    "NoOpCacheBackend",
    "DjangoCacheBackend",
    "set_cache_backend",
    "get_cache_backend",
    "async_fetch_list",
    "async_get_record",
    "async_count_records",
    "async_check_exists",
    "async_create_record",
    "async_update_record",
    "async_partial_update_record",
    "async_delete_record",
    "parse_nested_filters",
    "sync_create_record",
    "sync_update_record",
    "sync_partial_update_record",
    "sync_delete_record",
    "DeletePayload",
    "__version__",
]

