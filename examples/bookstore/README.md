# Bookstore Example (`django-generic-graphql`)

Minimal Django ASGI project demonstrating `django-generic-graphql` with zero-config models (`Category`, `Author`), fine-tuned query/mutation config (`Book`), lifecycle hooks, and GraphiQL.

## Quickstart

From `examples/bookstore/`:

```bash
cd examples/bookstore

# 1. Apply database migrations
python3 manage.py migrate

# 2. Seed sample data
python3 manage.py seed

# 3. Start the ASGI server (requires uvicorn)
uvicorn bookstore.asgi:application --host 127.0.0.1 --port 8000 --reload
```

Or run `uvicorn` directly from the repository root with `--app-dir`:

```bash
uvicorn bookstore.asgi:application --app-dir examples/bookstore --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000/graphql/async/` in your browser to use GraphiQL.

## Example Operations

### Query Books (Nested Filter + Search + Pagination)

```graphql
query {
  allBooks(
    filters: {
      author: { name: { icontains: "Orwell" } }
      rating: { gte: 4.5 }
    }
    orderBy: ["-published_date"]
    limit: 10
    offset: 0
  ) {
    total
    offset
    limit
    items {
      id
      title
      rating
      publishedDate
      author {
        id
        name
        email
      }
      category {
        id
        name
      }
    }
  }
}
```

### Create Book Mutation

```graphql
mutation {
  createBook(
    input: {
      title: "   Animal   Farm  "
      author: "1"
      category: "1"
      pages: 112
      rating: 4.8
    }
  ) {
    success
    errors
    data {
      id
      title
      author {
        name
      }
    }
  }
}
```
