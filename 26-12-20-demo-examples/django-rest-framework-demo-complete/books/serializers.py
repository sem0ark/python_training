from rest_framework import serializers

from books.models import Book


class BookSerializer(serializers.ModelSerializer):
    """Validate and serialize books at the HTTP boundary."""

    class Meta:
        model = Book
        fields = ["id", "title", "published_year", "isbn"]
        extra_kwargs = {
            "title": {"min_length": 1},
            "published_year": {"min_value": 0, "max_value": 3000},
            "isbn": {"min_length": 10, "max_length": 17},
        }
