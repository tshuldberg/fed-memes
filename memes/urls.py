from django.urls import include, path
from rest_framework.routers import DefaultRouter

from memes.views import CategoryViewSet, MemeViewSet, SearchAPIView, TagViewSet

router = DefaultRouter()
router.register("memes", MemeViewSet, basename="meme")
router.register("categories", CategoryViewSet, basename="category")
router.register("tags", TagViewSet, basename="tag")

urlpatterns = [
    path("", include(router.urls)),
    path("search/", SearchAPIView.as_view(), name="search"),
]
