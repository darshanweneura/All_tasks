from django.db import models
from django.contrib.auth.models import User as AuthUser

class User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    age = models.IntegerField()

    def __str__(self):
        return self.name

class LoginActivity(models.Model):
    ACTIVITY_CHOICES = [
        ('REGISTER', 'Registration'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
    ]

    user = models.ForeignKey(
        AuthUser,
        on_delete=models.CASCADE,   
        related_name='activity_logs'
    )

    activity = models.CharField(
        max_length=10,
        choices=ACTIVITY_CHOICES
    )

    timestamp = models.DateTimeField(
        auto_now_add=True
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.activity}"
    

class Profile(models.Model):
    user = models.OneToOneField(
        AuthUser,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    full_name = models.CharField(max_length=150)

    phone = models.CharField(max_length=10, unique=True)

    age = models.PositiveIntegerField()

    image = models.ImageField(
        upload_to='profile_images/',
        default='profile_images/default.png',
        blank=True
    )

    def __str__(self):
        return super().__str__()