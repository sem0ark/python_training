from django.db import IntegrityError
from rest_framework import status, viewsets
from rest_framework.request import Request
from rest_framework.response import Response

from books.models import Book
from books.serializers import BookSerializer


class BookViewSet(viewsets.ModelViewSet):
    """Expose the complete book CRUD workflow through REST endpoints."""

    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def create(
        self,
        request: Request,
        *arguments: object,
        **keyword_arguments: object,
    ) -> Response:
        """Create a book and translate database uniqueness errors to HTTP 409."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            self.perform_create(serializer)
        except IntegrityError:
            return Response(
                {"detail": "A book with this ISBN already exists"},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(
        self,
        request: Request,
        *arguments: object,
        **keyword_arguments: object,
    ) -> Response:
        """Replace a book and translate database uniqueness errors to HTTP 409."""
        partial = keyword_arguments.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        try:
            self.perform_update(serializer)
        except IntegrityError:
            return Response(
                {"detail": "A book with this ISBN already exists"},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(serializer.data)
