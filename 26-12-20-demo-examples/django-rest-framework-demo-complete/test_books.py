import os
from collections.abc import Iterator

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
import pytest
from django.core.management import call_command
from django.test import override_settings
from rest_framework.test import APIClient

django.setup()


@pytest.fixture
def api_client() -> Iterator[APIClient]:
    """Provide an API client backed by an isolated in-memory database."""
    database_settings = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }
    with override_settings(DATABASES=database_settings):
        call_command("migrate", verbosity=0)
        yield APIClient()


def test_book_crud_workflow(api_client: APIClient) -> None:
    """Verify that a book can be created, read, updated, and deleted."""
    book_data = {
        "title": "The Pragmatic Programmer",
        "published_year": 1999,
        "isbn": "9780135957059",
    }

    create_response = api_client.post("/books", book_data, format="json")
    book_identifier = create_response.data["id"]
    retrieve_response = api_client.get(f"/books/{book_identifier}")
    update_response = api_client.put(
        f"/books/{book_identifier}",
        {**book_data, "title": "Updated title"},
        format="json",
    )
    delete_response = api_client.delete(f"/books/{book_identifier}")

    assert create_response.status_code == 201
    assert retrieve_response.status_code == 200
    assert update_response.status_code == 200
    assert delete_response.status_code == 204


def test_duplicate_isbn_is_rejected(api_client: APIClient) -> None:
    """Verify that the model's unique ISBN constraint rejects duplicates."""
    book_data = {
        "title": "A book",
        "published_year": 2020,
        "isbn": "1234567890",
    }

    api_client.post("/books", book_data, format="json")
    duplicate_response = api_client.post("/books", book_data, format="json")

    assert duplicate_response.status_code == 400
