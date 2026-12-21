from django.db import models


class Book(models.Model):
    """Store the book data exposed by the CRUD API."""

    title = models.CharField(max_length=255)
    published_year = models.PositiveIntegerField()
    isbn = models.CharField(max_length=17, unique=True)

    class Meta:
        ordering = ["id"]
