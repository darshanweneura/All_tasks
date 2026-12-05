
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from tasks.models import Task
from .serializers import TaskSerializer, is_task_admin


class TaskViewSet(viewsets.ModelViewSet):

    serializer_class = TaskSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        tasks = Task.objects.select_related(
            'assigned_to',
            'created_by'
        )

        user = self.request.user

        # Admin sees all tasks
        if is_task_admin(user):

            return tasks.order_by('-created_at')

        # Normal users see only their tasks
        return tasks.filter(
            assigned_to=user
        ).order_by('-created_at')

