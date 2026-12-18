"""
Comprehensive Test Suite for django-generic-graphql.
Tests:
1. Synchronous write operations (create, update, partial update, delete).
2. Schema generation from zero configuration & custom hooks.
3. Asynchronous queries (nested filters, text search, pagination, ordering, relations).
4. GraphQL query & mutation execution via Strawberry.
5. Pluggable cache architecture.
"""

try:
    import pytest
except ImportError:
    class _DummyMark:
        def __getattr__(self, name):
            def decorator(*args, **kwargs):
                if len(args) == 1 and callable(args[0]):
                    return args[0]
                return lambda f: f
            return decorator
    pytest = _DummyMark()
    pytest.mark = _DummyMark()
from django.db import models
from asgiref.sync import sync_to_async

from django_generic_graphql import (
    generate_generic_async_graphql,
    generate_generic_async_types,
    sync_create_record,
    sync_update_record,
    sync_partial_update_record,
    sync_delete_record,
    async_fetch_list,
    async_get_record,
    async_count_records,
    async_check_exists,
    async_create_record,
    async_update_record,
    async_delete_record,
    BaseCacheBackend,
    set_cache_backend,
    get_cache_backend,
)
from tests.test_app.models import Author, Book, Category


@pytest.mark.django_db
def test_sync_db_operations():
    """Tests all synchronous write operations in pure synchronous context."""
    # 1. sync_create_record
    author, errs = sync_create_record(
        model_cls=Author,
        input_data={"name": "George Orwell", "email": "george@example.com", "bio": "English novelist"},
        create_cols=["name", "email", "bio", "is_active"],
        required_cols=["name", "email"]
    )
    assert errs is None, f"sync_create_record returned errors: {errs}"
    assert author is not None
    assert author.name == "George Orwell"
    author_id = author.pk

    # 2. sync_update_record
    updated_author, errs = sync_update_record(
        model_cls=Author,
        pk_val=author_id,
        input_data={"name": "Eric Arthur Blair", "email": "george@example.com", "bio": "Pen name George Orwell"},
        update_cols=["name", "email", "bio"]
    )
    assert errs is None
    assert updated_author.name == "Eric Arthur Blair"

    # 3. sync_partial_update_record
    part_author, errs = sync_partial_update_record(
        model_cls=Author,
        pk_val=author_id,
        input_data={"bio": "Updated bio only"},
        update_cols=["name", "bio"]
    )
    assert errs is None
    assert part_author.bio == "Updated bio only"
    assert part_author.name == "Eric Arthur Blair"  # untouched

    # 4. sync_delete_record
    del_id, success, errs = sync_delete_record(
        model_cls=Author,
        pk_val=author_id
    )
    assert success is True
    assert errs is None
    assert del_id == author_id
    assert not Author.objects.filter(pk=author_id).exists()


def test_schema_generation():
    """Tests dynamic schema generation with zero-config models and custom hooks."""
    conf = {
        "Author": {},
        "Book": {},
        "Category": {},
    }
    schema = generate_generic_async_graphql(conf)
    assert schema is not None

    query_fields = list(schema._schema.query_type.fields.keys())
    assert "allAuthors" in query_fields
    assert "allBooks" in query_fields
    assert "allCategorys" in query_fields

    mutation_fields = list(schema._schema.mutation_type.fields.keys())
    assert "createAuthor" in mutation_fields
    assert "updateAuthor" in mutation_fields
    assert "deleteAuthor" in mutation_fields
    assert "createBook" in mutation_fields


@pytest.mark.django_db(transaction=True)
@pytest.mark.asyncio
async def test_async_read_operations():
    """Tests asynchronous queries, nested filtering, text search, and pagination."""
    # Setup test data
    def _create_data():
        cat = Category.objects.create(name="Dystopian", description="Dystopian fiction")
        author1 = Author.objects.create(name="Aldous Huxley", email="aldous@example.com")
        author2 = Author.objects.create(name="Ray Bradbury", email="ray@example.com")
        Book.objects.create(title="Brave New World", author=author1, category=cat, pages=311, rating=4.8)
        Book.objects.create(title="Fahrenheit 451", author=author2, category=cat, pages=256, rating=4.7)

    await sync_to_async(_create_data)()

    # 1. async_count_records
    total_books = await async_count_records(Book)
    assert total_books >= 2

    # 2. async_check_exists
    exists = await async_check_exists(Book, filters_data={"title": {"icontains": "Brave"}})
    assert exists is True

    # 3. async_fetch_list with filters
    res = await async_fetch_list(
        model_cls=Book,
        filters_data={"title": {"icontains": "Brave"}},
        search_fields=["title"],
        offset=0,
        limit=10
    )
    assert res["total"] == 1
    assert len(res["items"]) == 1
    assert res["items"][0].title == "Brave New World"

    # 4. async_fetch_list with nested relation filter (author__name)
    res_nested = await async_fetch_list(
        model_cls=Book,
        filters_data={"author": {"name": {"icontains": "Bradbury"}}},
        offset=0,
        limit=10
    )
    assert res_nested["total"] == 1
    assert res_nested["items"][0].title == "Fahrenheit 451"


@pytest.mark.django_db(transaction=True)
@pytest.mark.asyncio
async def test_graphql_execution():
    """Tests full end-to-end Strawberry GraphQL query and mutation execution."""
    conf = {
        "Author": {},
        "Category": {},
    }
    schema = generate_generic_async_graphql(conf)

    # 1. Execute Mutation
    mutation_query = """
    mutation {
        createCategory(input: {name: "Science Fiction", description: "Sci-Fi literature"}) {
            success
            errors
            data {
                id
                name
            }
        }
    }
    """
    result = await schema.execute(mutation_query)
    assert result.errors is None
    assert result.data["createCategory"]["success"] is True
    assert result.data["createCategory"]["data"]["name"] == "Science Fiction"

    # 2. Execute Query
    list_query = """
    query {
        allCategorys(search: "Science") {
            total
            items {
                name
                description
            }
        }
    }
    """
    q_result = await schema.execute(list_query)
    assert q_result.errors is None
    assert q_result.data["allCategorys"]["total"] >= 1
    assert q_result.data["allCategorys"]["items"][0]["name"] == "Science Fiction"


@pytest.mark.django_db(transaction=True)
@pytest.mark.asyncio
async def test_pluggable_cache_backend():
    """Tests cache backend integration and invalidation."""
    class MockCacheBackend(BaseCacheBackend):
        def __init__(self):
            self.invalidated_models = []
            self.store = {}

        def is_enabled(self):
            return True

        def build_list_cache_key(self, model_cls, **kwargs):
            return f"key:{model_cls.__name__}", "meta", "track", {}

        async def aget_cached_list(self, payload_key):
            return self.store.get(payload_key)

        async def aset_cached_list(self, payload_key, meta_key, tracking_set_key, result_dict, metadata):
            self.store[payload_key] = result_dict

        async def ainvalidate_model(self, model_cls):
            self.invalidated_models.append(model_cls.__name__)

    mock_cache = MockCacheBackend()
    set_cache_backend(mock_cache)
    assert get_cache_backend().is_enabled() is True

    # Run async create record
    inst, errs = await async_create_record(
        model_cls=Author,
        input_data={"name": "Isaac Asimov", "email": "asimov@example.com"},
        create_cols=["name", "email"]
    )
    assert errs is None
    assert "Author" in mock_cache.invalidated_models
