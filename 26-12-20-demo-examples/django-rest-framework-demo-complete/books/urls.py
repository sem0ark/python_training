from rest_framework.routers import SimpleRouter

from books.views import BookViewSet

router = SimpleRouter(trailing_slash="")
router.register("books", BookViewSet, basename="book")

urlpatterns = router.urls
