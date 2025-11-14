from django.urls import path
from . import views

app_name = "ui"

urlpatterns = [
    path("", views.home, name="home"),
    path("tag/<slug:slug>/", views.tag_view, name="tag"),

    # ----- AUTH -----
    path("signup/", views.signup, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # ----- POSTS -----
    path("posts/create/", views.post_create, name="post_create"),
    path("posts/<int:pk>/", views.post_detail, name="post_detail"),
    path("posts/<int:pk>/like/", views.post_like, name="post_like"),        # AJAX
    path("posts/<int:pk>/comment/", views.post_comment, name="post_comment"),  # AJAX

    # ----- PROFILE -----
    path("profile/me/", views.profile_me_redirect, name="profile_me"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("profile/<str:username>/", views.profile_detail, name="profile_detail"),
]
