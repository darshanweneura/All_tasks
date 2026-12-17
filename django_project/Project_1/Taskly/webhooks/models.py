
import uuid
import secrets

from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.utils import timezone
from urllib.parse import urlsplit
import ipaddress


def generate_webhook_secret():
    return secrets.token_urlsafe(32)


class WebhookEndpoint(models.Model):

    name = models.CharField(
        max_length=150
    )

    url = models.URLField(
        max_length=500
    )

    secret = models.CharField(
        max_length=128,
        default=generate_webhook_secret,
        editable=False
    )

    events = models.JSONField(
        default=list
    )

    is_active = models.BooleanField(
        default=True
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        URLValidator(schemes=['https'])(self.url)

        parsed = urlsplit(self.url)

        hostname = parsed.hostname

        if not hostname:
            raise ValidationError({
                'url': 'A valid hostname is required.'
            })

        if parsed.username or parsed.password:
            raise ValidationError({
                'url': 'Credentials must not be included in the URL.'
            })

        if (
            hostname.lower() == 'localhost'
            or hostname.lower().endswith('.local')
        ):
            raise ValidationError({
                'url': 'Local webhook destinations are not allowed.'
            })

        try:
            address = ipaddress.ip_address(hostname)

            if not address.is_global:
                raise ValidationError({
                    'url': 'Private or reserved IP addresses are not allowed.'
                })

        except ValueError:
            pass

    def __str__(self):
        return self.name


class WebhookDelivery(models.Model):

    class Status(models.TextChoices):

        PENDING = 'PENDING', 'Pending'
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'

    endpoint = models.ForeignKey(
    WebhookEndpoint,
    on_delete=models.PROTECT,
    related_name='deliveries'
    )

    endpoint_name = models.CharField(
        max_length=150
    )

    endpoint_url = models.URLField(
        max_length=500
    )

    event_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False
    )

    event_type = models.CharField(
        max_length=100
    )

    payload = models.JSONField()

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )

    attempts = models.PositiveIntegerField(
        default=0
    )

    response_status = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    response_body = models.TextField(
        blank=True
    )

    last_error = models.TextField(
        blank=True
    )

    next_attempt_at = models.DateTimeField(
        default=timezone.now
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    delivered_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:

        ordering = ['-created_at']

        indexes = [
            models.Index(
                fields=['status', 'next_attempt_at']
            )
        ]

    def __str__(self):

        return f'{self.event_type} - {self.status}'
