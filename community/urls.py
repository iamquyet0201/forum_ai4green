from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TagViewSet, PostViewSet, ProfileViewSet, BadgeViewSet

router = DefaultRouter()
router.register(r"tags", TagViewSet, basename="tag")
router.register(r"posts", PostViewSet, basename="post")
router.register(r"profiles", ProfileViewSet, basename="profile")
router.register(r"badges", BadgeViewSet, basename="badge")

urlpatterns = [
    path("", include(router.urls)),
]
