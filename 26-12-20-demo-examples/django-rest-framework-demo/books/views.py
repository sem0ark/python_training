from rest_framework import viewsets

from books.models import Book
from books.serializers import BookSerializer


class BookViewSet(viewsets.ModelViewSet):
    """Expose the book CRUD workflow through REST endpoints."""

    # TODO: configure the queryset and serializer for the CRUD API.
    queryset = Book.objects.none()
    serializer_class = BookSerializer
