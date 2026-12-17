
import json
import time

import requests

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from webhooks.models import WebhookDelivery
from webhooks.security import (
    generate_signature,
    validate_public_webhook_url,
)


MAX_ATTEMPTS = 8


class Command(BaseCommand):

    help = 'Deliver pending Taskly webhooks.'

    def add_arguments(self, parser):

        parser.add_argument(
            '--limit',
            type=int,
            default=50
        )

    def handle(self, *args, **options):

        limit = options['limit']

        deliveries = WebhookDelivery.objects.filter(

            status=WebhookDelivery.Status.PENDING,

            next_attempt_at__lte=timezone.now()

        ).order_by('created_at')[:limit]

        processed = 0

        for delivery in deliveries:

            self.deliver(delivery)

            processed += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Processed {processed} webhook deliveries.'
            )
        )

    def deliver(self, delivery):

        delivery.attempts += 1

        delivery.save(
            update_fields=['attempts']
        )

        try:

            validate_public_webhook_url(
                delivery.endpoint_url
            )

            body = json.dumps(
                delivery.payload,
                separators=(',', ':'),
                ensure_ascii=False
            ).encode('utf-8')

            timestamp = str(int(time.time()))

            signature = generate_signature(
                delivery.endpoint.secret,
                timestamp,
                body
            )

            response = requests.post(

                delivery.endpoint_url,

                data=body,

                headers={

                    'Content-Type': 'application/json',

                    'User-Agent': 'Taskly-Webhooks/1.0',

                    'X-Taskly-Event': delivery.event_type,

                    'X-Taskly-Delivery': str(delivery.event_id),

                    'X-Taskly-Timestamp': timestamp,

                    'X-Taskly-Signature': signature,

                },

                timeout=(3, 10),

                allow_redirects=False

            )

            delivery.response_status = response.status_code

            delivery.response_body = response.text[:2000]

            if 200 <= response.status_code < 300:

                delivery.status = WebhookDelivery.Status.SUCCESS

                delivery.delivered_at = timezone.now()

                delivery.last_error = ''

                delivery.save()

                self.stdout.write(
                    f'Success: {delivery.event_type}'
                )

                return

            delivery.last_error = (
                f'HTTP {response.status_code}'
            )

            retryable = (
                response.status_code in (408, 429)
                or response.status_code >= 500
            )

            self.handle_failure(
                delivery,
                retryable
            )

        except (requests.RequestException, ValueError) as error:

            delivery.last_error = str(error)[:2000]

            self.handle_failure(
                delivery,
                retryable=True
            )

    def handle_failure(self, delivery, retryable):

        if retryable and delivery.attempts < MAX_ATTEMPTS:

            delay = min(
                60 * (2 ** delivery.attempts),
                21600
            )

            delivery.next_attempt_at = (
                timezone.now()
                + timedelta(seconds=delay)
            )

            delivery.status = WebhookDelivery.Status.PENDING

            delivery.save()

            self.stdout.write(
                self.style.WARNING(
                    f'Retry scheduled: {delivery.event_type}'
                )
            )

        else:

            delivery.status = WebhookDelivery.Status.FAILED

            delivery.save()

            self.stdout.write(
                self.style.ERROR(
                    f'Failed: {delivery.event_type}'
                )
            )
