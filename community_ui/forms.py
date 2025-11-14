# community_ui/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from community.models import Post, Comment, Profile


# ------------------ ĐĂNG KÝ NGƯỜI DÙNG ------------------
class SignUpForm(UserCreationForm):
    """Form tạo tài khoản người dùng mới."""
    email = forms.EmailField(
        required=True,
        help_text="Dùng để khôi phục mật khẩu khi cần.",
        widget=forms.EmailInput(attrs={
            "class": "border rounded w-full px-3 py-2",
            "placeholder": "Nhập email"
        })
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]
        widgets = {
            "username": forms.TextInput(attrs={
                "class": "border rounded w-full px-3 py-2",
                "placeholder": "Nhập tên người dùng"
            }),
            "password1": forms.PasswordInput(attrs={
                "class": "border rounded w-full px-3 py-2",
                "placeholder": "Nhập mật khẩu"
            }),
            "password2": forms.PasswordInput(attrs={
                "class": "border rounded w-full px-3 py-2",
                "placeholder": "Xác nhận mật khẩu"
            }),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Email này đã được sử dụng.")
        return email


# ------------------ BÀI VIẾT ------------------
class PostForm(forms.ModelForm):
    """Form tạo bài viết mới (đơn giản hóa cho test ban đầu)."""
    class Meta:
        model = Post
        fields = ["title", "description", "cover"]  # tạm bỏ materials/steps để test giao diện nhanh
        widgets = {
            "title": forms.TextInput(attrs={"class": "border rounded w-full px-3 py-2"}),
            "description": forms.Textarea(attrs={"rows": 3, "class": "border rounded w-full px-3 py-2"}),
        }


# ------------------ BÌNH LUẬN ------------------
class CommentForm(forms.ModelForm):
    """Form đăng bình luận."""
    class Meta:
        model = Comment
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Viết bình luận...",
                "class": "border rounded w-full px-3 py-2"
            })
        }


# ------------------ HỒ SƠ NGƯỜI DÙNG ------------------
class ProfileForm(forms.ModelForm):
    """Form chỉnh sửa thông tin hồ sơ cá nhân (bio)."""
    class Meta:
        model = Profile
        fields = ["bio"]  # có thể thêm "role" nếu muốn user chọn vai trò
        widgets = {
            "bio": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Giới thiệu ngắn gọn về bạn",
                "class": "border rounded w-full px-3 py-2"
            })
        }


class AvatarForm(forms.ModelForm):
    """Form cập nhật ảnh đại diện."""
    class Meta:
        model = Profile
        fields = ["avatar"]
        widgets = {
            "avatar": forms.ClearableFileInput(attrs={"class": "border rounded w-full"})
        }