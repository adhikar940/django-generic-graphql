"""Lifecycle hooks for the bookstore example."""


def normalize_book_title(instance, info, input_data):
    """Trim extra whitespace from book titles before saving."""
    if instance.title:
        instance.title = " ".join(instance.title.split())
