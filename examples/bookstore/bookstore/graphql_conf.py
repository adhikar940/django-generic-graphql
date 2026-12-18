"""GraphQL engine configuration for the bookstore example."""

GRAPHQL_CONF = {
    # Zero configuration: generates allCategorys + CRUD mutations
    "Category": {},
    # Zero configuration: generates allAuthors + CRUD mutations
    "Author": {},
    # Fine-tuned configuration with nested filters, search, ordering, and hooks
    "Book": {
        "queries": {
            "list": {
                "filter_fields": {
                    "title": ["exact", "icontains", "istartswith"],
                    "author": ["exact"],
                    "category": ["exact", "isnull"],
                    "rating": ["exact", "gte", "lte"],
                    "published_date": ["exact", "gte", "lte", "year"],
                },
                "search_fields": ["title", "author__name"],
                "ordering_fields": ["published_date", "rating", "title"],
                "filter_depth": 3,
            }
        },
        "mutations": {
            "create": {
                "before_save": "library.hooks.normalize_book_title",
            },
            "update": True,
            "delete": True,
        },
    },
}
