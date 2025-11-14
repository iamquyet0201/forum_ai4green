from django.contrib import admin
from .models import Profile, Tag, Post, Comment, Like, Badge, Report

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "author", "likes_count", "comments_count", "is_published", "is_flagged", "created_at")
    list_filter = ("is_published", "is_flagged", "tags")
    search_fields = ("title", "description")

admin.site.register([Profile, Tag, Comment, Like, Badge, Report])
