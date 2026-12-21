# Django REST Framework books demo starter

A partially completed live-demo application using Django REST Framework and PostgreSQL.

Complete the TODOs in the project before starting the services. The Docker Compose, Dockerfile, and dependency files are ready to use.

## Implementation Instructions

Complete the TODOs in this order. Keep the API paths without trailing slashes so they match the FastAPI demonstration.

1. Define the `Book` model in `books/models.py`.

   - Add a required `title` string with a maximum length of 255 characters.
   - Add a required non-negative `published_year` integer.
   - Add a required `isbn` string with a maximum length of 17 characters and a uniqueness constraint.
   - Configure the default ordering by `id` so list responses are deterministic.

   The model describes the database table. Django turns these fields into columns:

   ```python
   from django.db import models


   class Book(models.Model):
       title = models.CharField(max_length=255)
       published_year = models.PositiveIntegerField()
       isbn = models.CharField(max_length=17, unique=True)

       class Meta:
           ordering = ["id"]
   ```

2. Configure `BookSerializer` in `books/serializers.py`.

   - Use `ModelSerializer`.
   - Expose `id`, `title`, `published_year`, and `isbn`.
   - Require a title between 1 and 255 characters.
   - Require `published_year` to be between 0 and 3000.
   - Require an ISBN between 10 and 17 characters.

   A `ModelSerializer` converts model instances to JSON and validates incoming JSON:

   ```python
   from rest_framework import serializers

   from books.models import Book


   class BookSerializer(serializers.ModelSerializer):
       class Meta:
           model = Book
           fields = ["id", "title", "published_year", "isbn"]
           extra_kwargs = {
               "title": {"min_length": 1},
               "published_year": {"min_value": 0, "max_value": 3000},
               "isbn": {"min_length": 10, "max_length": 17},
           }
   ```

3. Configure `BookViewSet` in `books/views.py`.

   - Use `ModelViewSet` to provide list, create, retrieve, update, and delete behavior.
   - Set the queryset to all books.
   - Set `BookSerializer` as the serializer class.

   `ModelViewSet` supplies the standard CRUD actions automatically. The two attributes tell DRF which records and representation to use:

   ```python
   from rest_framework import viewsets

   from books.models import Book
   from books.serializers import BookSerializer


   class BookViewSet(viewsets.ModelViewSet):
       queryset = Book.objects.all()
       serializer_class = BookSerializer
   ```

4. Register the API routes in `books/urls.py`.

   - Create a `SimpleRouter` with `trailing_slash=""`.
   - Register `BookViewSet` under the `books` prefix.
   - Expose the router's URL patterns as `urlpatterns`.

   A router maps HTTP methods to the ViewSet actions. Disabling the trailing slash keeps the paths consistent with the FastAPI demo:

   ```python
   from rest_framework.routers import SimpleRouter

   from books.views import BookViewSet

   router = SimpleRouter(trailing_slash="")
   router.register("books", BookViewSet, basename="book")

   urlpatterns = router.urls
   ```

5. Configure the project routes in `config/urls.py`.

   - Add a `health_check` function returning `{"status": "ok"}` as JSON.
   - Map it to `/health`.
   - Include `books.urls` at the project root so the API is available at `/books`.

   The project URL configuration combines the health endpoint and the router-generated book routes:

   ```python
   from django.http import HttpRequest, JsonResponse
   from django.urls import include, path


   def health_check(request: HttpRequest) -> JsonResponse:
       return JsonResponse({"status": "ok"})


   urlpatterns = [
       path("health", health_check, name="health"),
       path("", include("books.urls")),
   ]
   ```

6. Create and apply the database migration.

   ```bash
   uv run python manage.py makemigrations books
   uv run python manage.py migrate
   ```

   7. Verify the implementation before presenting the demo.

   ```bash
   uv run python manage.py check
   uv run python manage.py makemigrations --check --dry-run
   uv run python manage.py runserver
   ```

   Check that `GET /health` returns HTTP 200, that the books endpoint supports the complete CRUD flow, and that a duplicate ISBN is rejected.

   Example requests:

   ```bash
   curl http://localhost:8000/health

   curl -X POST http://localhost:8000/books \
     -H 'Content-Type: application/json' \
     -d '{"title":"The Pragmatic Programmer","published_year":1999,"isbn":"9780135957059"}'

   curl http://localhost:8000/books

   curl -X PUT http://localhost:8000/books/1 \
     -H 'Content-Type: application/json' \
     -d '{"title":"Updated title","published_year":2000,"isbn":"9780135957059"}'

   curl -X DELETE http://localhost:8000/books/1
   ```

   The main Django concepts in this exercise are:

   - **Model:** defines and queries database records.
   - **Serializer:** validates request data and formats response data.
   - **ViewSet:** implements the API behavior.
   - **Router:** generates URL patterns for the ViewSet.
   - **Migration:** records database schema changes so they can be applied consistently.

## Run with Docker Compose

```bash
docker compose up --build
```

Then open:

- Browsable API: <http://localhost:8000/books>
- Health check: <http://localhost:8000/health>

The completed API should expose:

- `GET /books`
- `POST /books`
- `GET /books/{book_id}`
- `PUT /books/{book_id}`
- `DELETE /books/{book_id}`

Stop the services with `docker compose down`. Add `-v` when you also want to remove the PostgreSQL data volume.

## Run locally

Start PostgreSQL first, then run:

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

The database connection can be configured with `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`.
