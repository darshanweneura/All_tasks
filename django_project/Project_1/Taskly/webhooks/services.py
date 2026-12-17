
import uuid

from django.utils import timezone

from .models import WebhookEndpoint, WebhookDelivery


ALLOWED_EVENTS = {

    'task.created',
    'task.updated',
    'task.completed',
    'task.assigned',
    'task.deleted',

    'user.registered',
    'user.deactivated',
    'user.activated',

}


def enqueue_event(event_type, data):

    if event_type not in ALLOWED_EVENTS:
        raise ValueError(f'Unsupported webhook event: {event_type}')

    endpoints = WebhookEndpoint.objects.filter(
        is_active=True
    )

    deliveries = []

    event_id = uuid.uuid4()

    for endpoint in endpoints:

        if event_type not in endpoint.events:
            continue

        payload = {

            'id': str(event_id),

            'type': event_type,

            'created_at': timezone.now().isoformat(),

            'data': data,

        }

        delivery = WebhookDelivery.objects.create(

            endpoint=endpoint,

            endpoint_name=endpoint.name,

            endpoint_url=endpoint.url,

            event_id=event_id,

            event_type=event_type,

            payload=payload,

        )

        deliveries.append(delivery)

    return deliveries
