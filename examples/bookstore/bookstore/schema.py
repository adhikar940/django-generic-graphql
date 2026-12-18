"""Compiled async Strawberry GraphQL schema for the bookstore example."""

from django_generic_graphql import generate_generic_async_graphql

from .graphql_conf import GRAPHQL_CONF

schema = generate_generic_async_graphql(GRAPHQL_CONF)
