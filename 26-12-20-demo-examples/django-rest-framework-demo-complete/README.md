# Django REST Framework books demo

A small live-demo application using Django REST Framework and PostgreSQL.

## Run with Docker Compose

```bash
docker compose up --build
```

Then open:

- Browsable API: <http://localhost:8000/books>
- Health check: <http://localhost:8000/health>

The API exposes a complete CRUD flow for books:

- `GET /books`
- `POST /books`
- `GET /books/{book_id}`
- `PUT /books/{book_id}`
- `DELETE /books/{book_id}`

Example request:

```bash
curl -X POST http://localhost:8000/books \
  -H 'Content-Type: application/json' \
  -d '{"title":"The Pragmatic Programmer","published_year":1999,"isbn":"9780135957059"}'
```

Stop the services with `docker compose down`. Add `-v` when you also want to remove the PostgreSQL data volume.

## Run locally

Start PostgreSQL first, then run:

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

The database connection can be configured with `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`.
