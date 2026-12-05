
from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager
import uuid
from django.conf import settings
from django.core.validators import (
    RegexValidator,
    MinValueValidator,
    MaxValueValidator,
)


# Mobile number validation
mobile_validator = RegexValidator(
    regex=r"^\+?[0-9]{10,15}$",
    message="Enter a valid mobile number."
)


# Custom User Manager
class CustomUserManager(UserManager):

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields["role"] = "ADMIN"

        return super().create_superuser(
            username,
            email,
            password,
            **extra_fields
        )


# Custom User Model
class CustomUser(AbstractUser):

    # User Roles
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        USER = "USER", "User"

    # Custom Fields
    email = models.EmailField(unique=True)

    mobile_number = models.CharField(
        max_length=16,
        unique=True,
        validators=[mobile_validator]
    )

    age = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(120)
        ]
    )

    profile_photo = models.ImageField(
        upload_to="profile_photos/",
        blank=True,
        null=True
    )

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.USER
    )

    # Custom Manager
    objects = CustomUserManager()

    REQUIRED_FIELDS = [
        "email",
        "mobile_number",
        "age"
    ]

    def __str__(self):
        return self.username


class AuthTokenSession(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='jwt_sessions'
    )

    session_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    refresh_jti = models.UUIDField(
        default=uuid.uuid4,
        editable=False
    )

    expires_at = models.DateTimeField()

    revoked_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"JWT session - {self.user.username}"


class PasswordResetChallenge(models.Model):

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='password_reset_challenges'
    )

    token_hash = models.CharField(
        max_length=64
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    expires_at = models.DateTimeField()

    used_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Password reset - {self.user.username}"

