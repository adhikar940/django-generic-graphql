# django-generic-graphql

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python Versions](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)](https://pypi.org)
[![Django Versions](https://img.shields.io/badge/django-4.2%20%7C%205.0%20%7C%205.1-green)](https://djangoproject.com)
[![Strawberry GraphQL](https://img.shields.io/badge/GraphQL-Strawberry-orange)](https://strawberry.rocks)

An automated, config-driven **Asynchronous GraphQL Engine for Django** powered by **Strawberry GraphQL**.

`django-generic-graphql` dynamically inspects your Django models and generates production-ready asynchronous queries, nested relational filters, full text search, pagination, and atomic CRUD mutations with **zero boilerplate**.

---

## 🌟 Key Features

1. **Native Asynchronous Execution**:
   - Resolvers run as native `async def` functions under ASGI (Uvicorn, Granian, Daphne).
   - High-concurrency, non-blocking I/O.

2. **Deterministic Database Separation (Zero SynchronousOnlyOperation Leaks)**:
   - **Read Layer (`async_db_operations.py`)**: All queries use Django's native async APIs (`acount()`, `aget()`, `aexists()`, async iterators) with automatic `select_related` relational optimization derived directly from the GraphQL selection set AST.
   - **Write Layer (`sync_db_operations.py`)**: All write operations run synchronously inside atomic transactions with full model validation (`full_clean()`), wrapped thread-sensitively in `sync_to_async`.

3. **Zero-Configuration Support (`"ModelName": {}`)**:
   - Automatically generates list queries (`allAuthors`, `allBooks`) with top-down nested filters, text search, multi-column ordering, and pagination.
   - Automatically generates CRUD mutations (`create`, `update`, `partialUpdate`, `delete`).

4. **Deep Nested Filtering**:
   - Structured operator filters (`exact`, `icontains`, `gt`, `gte`, `lt`, `lte`, `in`, `range`, `isnull`, etc.).
   - Relationship traversals (e.g. filter books by `author: { name: { icontains: "Orwell" } }`).

5. **Pluggable Caching Architecture**:
   - Decoupled cache backend interface.
   - Supports Django's native async cache, Valkey, Redis, or custom invalidation strategies. Default is zero-overhead `NoOpCacheBackend`.

---

## 📦 Installation

```bash
pip install django-generic-graphql
```

Or install directly from GitHub:
```bash
pip install git+https://github.com/your-username/django-generic-graphql.git
```

### Dependencies
* Python `>= 3.10`
* Django `>= 4.2`
* Strawberry GraphQL `>= 0.210.0`
* asgiref `>= 3.7.0`

---

## 🚀 Quickstart (Under 2 Minutes)

### 1. Define your Configuration (`graphql_conf.py`)

```python
GRAPHQL_CONF = {
    # Zero configuration: Automatically generates list query + CRUD mutations
    "Author": {},

    # Fine-tuned configuration:
    "Book": {
        "queries": {
            "list": {
                "search_fields": ["title", "description"],
                "ordering_fields": ["published_date", "rating"],
                "filter_depth": 3,
            }
        },
        "mutations": {
            "create": {
                "before_save": "myapp.hooks.assign_defaults",
                "after_save": "myapp.hooks.notify_subscribers"
            },
            "update": True,
            "delete": True,
        }
    }
}
```

### 2. Generate the Compiled Strawberry Schema (`schema.py`)

```python
from django_generic_graphql import generate_generic_async_graphql
from .graphql_conf import GRAPHQL_CONF

schema = generate_generic_async_graphql(GRAPHQL_CONF)
```

### 3. Expose the ASGI GraphQL View (`urls.py`)

```python
from django.urls import path
from strawberry.django.views import AsyncGraphQLView
from .schema import schema

urlpatterns = [
    path("graphql/async/", AsyncGraphQLView.as_view(schema=schema)),
]
```

### 4. Run with an ASGI Server

```bash
uvicorn myproject.asgi:application --host 0.0.0.0 --port 8000 --reload
```

Open your browser at `http://127.0.0.1:8000/graphql/async/` to explore your auto-generated GraphQL API!

---

## 🔍 Example GraphQL Queries

### 1. Paginated Query with Nested Filters, Search & Ordering

```graphql
query {
  allBooks(
    filters: {
      author: {
        name: {
          icontains: "Orwell"
        }
      }
      rating: {
        gte: 4.5
      }
    }
    search: "1984"
    orderBy: ["-published_date"]
    limit: 10
    offset: 0
  ) {
    total
    offset
    limit
    data {
      id
      title
      rating
      author {
        id
        name
        email
      }
    }
  }
}
```

---

## ✏️ Example GraphQL Mutations

### 1. Create Record
```graphql
mutation {
  createAuthor(
    input: {
      name: "George Orwell"
      email: "george@example.com"
      bio: "English novelist and essayist"
    }
  ) {
    success
    errors
    data {
      id
      name
    }
  }
}
```

### 2. Update Record
```graphql
mutation {
  updateAuthor(
    id: "1"
    input: {
      bio: "Updated author biography"
    }
  ) {
    success
    errors
    data {
      id
      bio
    }
  }
}
```

### 3. Delete Record
```graphql
mutation {
  deleteAuthor(id: "1") {
    success
    errors
    id
  }
}
```

---

## ⚙️ Advanced Configuration Reference

### Lifecycle Hooks
You can define synchronous or asynchronous hook callables:

```python
GRAPHQL_CONF = {
    "Order": {
        "queries": {
            "list": {
                "get_queryset": "orders.hooks.tenant_filter",
            }
        },
        "mutations": {
            "create": {
                "before_save": "orders.hooks.validate_inventory",
                "after_save": "orders.hooks.send_invoice",
            },
            "delete": {
                "before_delete": "orders.hooks.audit_log",
            }
        }
    }
}
```

#### Hook Signatures:
* **`get_queryset(qs, info, **kwargs) -> QuerySet`**
* **`before_save(instance, info, input_data)`**
* **`after_save(instance, info)`**
* **`before_delete(instance, info)`**
* **`after_delete(pk_val, info)`**

---

## ⚡ Pluggable Caching

`django-generic-graphql` includes a decoupled caching architecture:

```python
from django_generic_graphql import set_cache_backend, DjangoCacheBackend

# Option 1: Use Django's built-in async cache
set_cache_backend(DjangoCacheBackend(cache_name="default", ttl=3600))

# Option 2: Pass into generate_generic_async_graphql directly
schema = generate_generic_async_graphql(
    GRAPHQL_CONF,
    cache_backend=my_custom_cache
)

# Option 3: Configure in Django settings.py
DJANGO_GENERIC_GRAPHQL_CACHE_BACKEND = "myproject.cache.MyCustomCacheBackend"
```

To implement a custom cache backend (such as Valkey or Redis with tracking sets), simply inherit from `BaseCacheBackend`:

```python
from django_generic_graphql import BaseCacheBackend

class ValkeyCacheBackend(BaseCacheBackend):
    def is_enabled(self) -> bool:
        return True

    async def aget_cached_list(self, payload_key):
        ...

    async def aset_cached_list(self, payload_key, meta_key, tracking_set_key, result_dict, metadata):
        ...

    async def ainvalidate_model(self, model_cls):
        ...
```

---

## 🧪 Running Tests

```bash
# Clone the repository
git clone https://github.com/your-username/django-generic-graphql.git
cd django-generic-graphql

# Install development dependencies
pip install -e ".[test]"

# Run test suite
pytest
```

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.
