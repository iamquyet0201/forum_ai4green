from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import F
from django.utils.html import strip_tags

from .models import Profile, Tag, Post, Comment, Like, Badge, Report
from .serializers import (
    ProfileSerializer, TagSerializer, PostSerializer,
    CommentSerializer, LikeSerializer, BadgeSerializer, ReportSerializer
)
from .permissions import IsAuthorOrReadOnly

BANNED = {"tự sát", "suicide", "hate"}

def violates(content: str) -> bool:
    text = strip_tags(content or "").lower()
    return any(w in text for w in BANNED)

class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    lookup_field = "slug"
    filterset_fields = ["name"]
    search_fields = ["name"]

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author").prefetch_related("tags").all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthorOrReadOnly]
    filterset_fields = ["author", "is_published", "tags__slug", "remix_of"]
    search_fields = ["title", "description", "materials"]
    ordering_fields = ["created_at", "likes_count", "comments_count"]

    def perform_create(self, serializer):
        data = self.request.data
        if violates(data.get("title", "")) or violates(data.get("description", "")):
            return Response({"detail": "Content blocked by policy."}, status=400)
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if created:
            Post.objects.filter(pk=post.pk).update(likes_count=F("likes_count") + 1)
        return Response({"liked": True})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def unlike(self, request, pk=None):
        post = self.get_object()
        deleted, _ = Like.objects.filter(user=request.user, post=post).delete()
        if deleted:
            Post.objects.filter(pk=post.pk).update(likes_count=F("likes_count") - 1)
        return Response({"liked": False})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def comment(self, request, pk=None):
        post = self.get_object()
        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if violates(serializer.validated_data.get("content")):
            return Response({"detail": "Comment blocked by policy."}, status=400)
        serializer.save(author=request.user, post=post)
        Post.objects.filter(pk=post.pk).update(comments_count=F("comments_count") + 1)
        return Response(serializer.data, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def report(self, request, pk=None):
        post = self.get_object()
        reason = str(request.data.get("reason", ""))[:140]
        rep = Report.objects.create(reporter=request.user, post=post, reason=reason)
        post.is_flagged = True
        post.save(update_fields=["is_flagged"])
        return Response({"reported": True, "id": rep.id})

class ProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Profile.objects.select_related("user").all()
    serializer_class = ProfileSerializer
    filterset_fields = ["role"]
    search_fields = ["user__username", "bio"]

class BadgeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Badge.objects.all()
    serializer_class = BadgeSerializer
