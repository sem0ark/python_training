# FastAPI books demo starter

A partially completed live-demo application using FastAPI, Peewee, and PostgreSQL.

Complete the TODOs in `main.py` before starting the services. The `docker-compose.yml`, `Dockerfile`, and dependency files are ready to use.

## Run with Docker Compose

```bash
docker compose up --build
```

Then open:

- Swagger UI: <http://localhost:8000/docs>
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
uv run uvicorn main:app --reload
```

The database connection can be configured with `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`.
