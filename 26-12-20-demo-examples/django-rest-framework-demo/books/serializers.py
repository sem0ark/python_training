from rest_framework import serializers

from books.models import Book


class BookSerializer(serializers.ModelSerializer):
    """Serialize and validate books at the HTTP boundary."""

    # TODO: configure the serializer fields and validation.
    class Meta:
        model = Book
        fields = []
