from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Sum
from django.urls import reverse
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from community.models import Profile, Post, Comment, Tag, Like, Badge, LeafCoinTransaction

from .forms import (
    SignUpForm,
    PostForm,
    CommentForm,
    ProfileForm,
    AvatarForm,
)

# ------------------------- HOME / TAG -------------------------
def home(request):
    q = request.GET.get("q", "").strip()
    posts = (
        Post.objects.filter(is_published=True)
        .select_related("author")
        .prefetch_related("tags")
        .order_by("-created_at")
    )
    if q:
        posts = posts.filter(Q(title__icontains=q) | Q(description__icontains=q))

    tags = Tag.objects.all().order_by("name")
    return render(request, "ui/home.html", {"posts": posts, "tags": tags, "q": q})

def tag_view(request, slug):
    tag = get_object_or_404(Tag, slug=slug)
    posts = (
        Post.objects.filter(is_published=True, tags=tag)
        .select_related("author")
        .prefetch_related("tags")
        .order_by("-created_at")
    )
    tags = Tag.objects.all().order_by("name")
    return render(
        request,
        "ui/home.html",
        {"posts": posts, "tags": tags, "active_tag": tag},
    )

# ------------------------- AUTH -------------------------
def signup(request):
    if request.user.is_authenticated:
        return redirect("ui:home")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Tạo tài khoản thành công!")
            return redirect("ui:home")
    else:
        form = SignUpForm()

    return render(request, "ui/auth_signup.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        u = request.POST.get("username")
        p = request.POST.get("password")
        user = authenticate(request, username=u, password=p)
        if user:
            login(request, user)
            return redirect("ui:home")
        messages.error(request, "Sai tên đăng nhập hoặc mật khẩu.")
    return render(request, "ui/auth_login.html")

def logout_view(request):
    logout(request)
    return redirect("ui:home")

# ------------------------- POSTS -------------------------
def post_detail(request, pk):
    post = get_object_or_404(
        Post.objects.select_related("author").prefetch_related("tags", "comments"),
        pk=pk,
    )
    cform = CommentForm()
    return render(request, "ui/post_detail.html", {"post": post, "cform": cform})

@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.materials = [
                {"name": "bottle_cap", "qty": 4},
                {"name": "tongue_depressor", "qty": 2},
            ]
            post.steps = ["Vẽ trục", "Đục lỗ nắp", "Gắn trục", "Lắp bánh", "Thử lăn", "Trang trí"]
            post.save()
            messages.success(request, "Đăng bài thành công!")
            return redirect("ui:post_detail", pk=post.pk)
    else:
        form = PostForm()
    return render(request, "ui/post_create.html", {"form": form})

@login_required
@require_POST
def post_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author_id == request.user.id:
        return JsonResponse({"ok": False, "msg": "Bạn không thể thích bài của chính mình."}, status=400)

    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if created:
        post.likes_count = (post.likes_count or 0) + 1
        post.save(update_fields=["likes_count"])
        if hasattr(post.author, "profile"):
            p = post.author.profile
            p.leaf_coins += 1
            p.save(update_fields=["leaf_coins"])
            LeafCoinTransaction.objects.create(user=post.author, amount=1, reason="post_got_liked", ref_post=post)
        liked = True
    else:
        like.delete()
        post.likes_count = max(0, (post.likes_count or 0) - 1)
        post.save(update_fields=["likes_count"])
        liked = False

    return JsonResponse({"ok": True, "liked": liked, "count": post.likes_count})

@login_required
@require_POST
def post_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        c = form.save(commit=False)
        c.author = request.user
        c.post = post
        c.save()
        post.comments_count = (post.comments_count or 0) + 1
        post.save(update_fields=["comments_count"])
        return JsonResponse({
            "ok": True,
            "comment": {
                "author": c.author.username,
                "text": c.content,  # Sửa từ c.text thành c.content
                "created_at": c.created_at.strftime("%Y-%m-%d %H:%M"),
            },
            "comments_count": post.comments_count
        })
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)

# ------------------------- PROFILE -------------------------
def profile_detail(request, username):
    u = get_object_or_404(User.objects.select_related("profile"), username=username)

    posts = (
        Post.objects.filter(author=u)
        .select_related("author")
        .prefetch_related("tags")
        .order_by("-created_at")
    )

    stats = {
        "posts": posts.count(),
        "likes_received": posts.aggregate(s=Sum("likes_count"))["s"] or 0,
        "comments_received": posts.aggregate(s=Sum("comments_count"))["s"] or 0,
    }

    badges = u.badges.all() if hasattr(u, "badges") else Badge.objects.none()
    is_owner = request.user.is_authenticated and request.user.id == u.id

    return render(
        request,
        "ui/profile_detail.html",
        {
            "u": u,
            "is_owner": is_owner,
            "posts": posts,
            "stats": stats,
            "badges": badges,
        },
    )

@login_required
def profile_me_redirect(request):
    return redirect("ui:profile_detail", username=request.user.username)

@login_required
def profile_edit(request):
    profile = request.user.profile
    if request.method == "POST":
        pform = ProfileForm(request.POST, instance=profile)
        aform = AvatarForm(request.POST, request.FILES, instance=profile)
        if pform.is_valid() and aform.is_valid():
            pform.save()
            aform.save()
            messages.success(request, "Cập nhật hồ sơ thành công!")
            return redirect("ui:profile_detail", username=request.user.username)
    else:
        pform = ProfileForm(instance=profile)
        aform = AvatarForm(instance=profile)

    return render(request, "ui/profile_edit.html", {"pform": pform, "aform": aform})