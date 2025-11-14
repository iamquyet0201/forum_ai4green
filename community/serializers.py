from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile, Tag, Post, Comment, Like, Badge, Report

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name", "slug"]

class ProfileSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Profile
        fields = ["user", "role", "bio", "avatar", "points"]

class CommentSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "author", "author_username", "post", "content", "created_at"]
        read_only_fields = ["author", "created_at"]

class PostSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(source="author.username", read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(many=True, write_only=True, queryset=Tag.objects.all(), source="tags")

    class Meta:
        model = Post
        fields = [
            "id", "author", "author_username", "title", "description",
            "materials", "steps", "cover", "images", "tags", "tag_ids",
            "remix_of", "is_published", "is_flagged",
            "likes_count", "comments_count", "created_at", "updated_at",
        ]
        read_only_fields = ["author", "likes_count", "comments_count", "is_flagged", "created_at", "updated_at"]

    def create(self, validated_data):
        request = self.context.get("request")
        validated_data["author"] = request.user
        return super().create(validated_data)

class LikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = ["id", "user", "post", "created_at"]
        read_only_fields = ["user", "created_at"]

class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ["code", "name", "description", "icon"]

class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ["id", "reporter", "post", "reason", "created_at"]
        read_only_fields = ["reporter", "created_at"]
