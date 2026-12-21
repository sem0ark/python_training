from django.apps import AppConfig


class BooksConfig(AppConfig):
    """Configure the books application used by the API."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "books"
