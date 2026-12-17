
from django.contrib import admin

from .models import (
    WebhookEndpoint,
    WebhookDelivery,
)


@admin.register(WebhookEndpoint)
class WebhookEndpointAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'url',
        'is_active',
        'created_at',
    )

    list_filter = (
        'is_active',
        'created_at',
    )

    search_fields = (
        'name',
        'url',
    )

    readonly_fields = (
        'secret',
        'created_at',
        'updated_at',
    )


@admin.register(WebhookDelivery)
class WebhookDeliveryAdmin(admin.ModelAdmin):

    list_display = (
        'event_type',
        'endpoint_name',
        'status',
        'attempts',
        'response_status',
        'created_at',
    )

    list_filter = (
        'status',
        'event_type',
        'created_at',
    )

    search_fields = (
        'event_type',
        'endpoint_name',
    )

    readonly_fields = (
        'endpoint',
        'endpoint_name',
        'endpoint_url',
        'event_id',
        'event_type',
        'payload',
        'status',
        'attempts',
        'response_status',
        'response_body',
        'last_error',
        'next_attempt_at',
        'created_at',
        'delivered_at',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
