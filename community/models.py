from django.conf import settings
from django.db import models
from django.utils.text import slugify

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    bio = models.CharField(max_length=200, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    leaf_coins = models.IntegerField(default=0)  # Đã có trường này

    def __str__(self):
        return f"{self.user.username} Profile"

class Tag(models.Model):
    name = models.CharField(max_length=40, unique=True)
    slug = models.SlugField(max_length=60, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts")
    title = models.CharField(max_length=120)
    description = models.TextField()
    materials = models.JSONField(default=list)  # ex: [{"name":"bottle_cap","qty":4}]
    steps = models.JSONField(default=list)      # ex: ["Cut", "Glue", ...]
    cover = models.ImageField(upload_to="posts/covers/", blank=True, null=True)
    images = models.JSONField(default=list, blank=True)  # optional: extra image urls
    tags = models.ManyToManyField(Tag, blank=True)
    remix_of = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="remixes")

    is_published = models.BooleanField(default=True)
    is_flagged = models.BooleanField(default=False)

    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

class Comment(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "post")

class Badge(models.Model):
    code = models.SlugField(unique=True)
    name = models.CharField(max_length=60)
    description = models.CharField(max_length=200, blank=True)
    icon = models.CharField(max_length=120, blank=True)  # lucide name or URL
    users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="badges", blank=True)

class Report(models.Model):
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    reason = models.CharField(max_length=140)
    created_at = models.DateTimeField(auto_now_add=True)

class LeafCoinTransaction(models.Model):
    EARN = "earn"
    SPEND = "spend"
    KIND_CHOICES = [(EARN, "Earn"), (SPEND, "Spend")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="coin_txns")
    amount = models.IntegerField()  # dương cho earn, âm cho spend (nếu muốn)
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default=EARN)
    reason = models.CharField(max_length=100)  # "post_created", "post_liked", "comment_created"...
    ref_post = models.ForeignKey("Post", on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

# ================= LEAF COIN SYSTEM ==================
# Thêm field vào Profile nếu chưa có
if not hasattr(Profile, "leaf_coins"):
    from django.db import models as m
    Profile.add_to_class("leaf_coins", m.IntegerField(default=0))