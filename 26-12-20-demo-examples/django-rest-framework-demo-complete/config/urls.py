from django.http import HttpRequest, JsonResponse
from django.urls import include, path


def health_check(request: HttpRequest) -> JsonResponse:
    """Report service availability without requiring database access."""
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("health", health_check, name="health"),
    path("", include("books.urls")),
]
