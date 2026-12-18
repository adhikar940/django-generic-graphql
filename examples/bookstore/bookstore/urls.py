"""URL configuration for the bookstore example project."""

from django.urls import path
from strawberry.django.views import AsyncGraphQLView

from .schema import schema

urlpatterns = [
    path("graphql/async/", AsyncGraphQLView.as_view(schema=schema)),
]
