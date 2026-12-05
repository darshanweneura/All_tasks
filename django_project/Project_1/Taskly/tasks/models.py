
from django.db import models
from django.conf import settings


class Task(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PROCESS = 'PROCESS', 'In Process'
        COMPLETED = 'COMPLETED', 'Completed'

    # Task information
    task_name = models.CharField(
        max_length=200
    )

    description = models.TextField()

    # User to whom the task is assigned
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='assigned_tasks'
    )

    # User who created the task
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_tasks'
    )

    # Task status
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING
    )

    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.task_name
