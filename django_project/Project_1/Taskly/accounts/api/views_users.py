
from django.utils import timezone

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from accounts.models import CustomUser, AuthTokenSession

from .permissions import IsTaskAdmin
from .serializers import UserSerializer


class AdminUserViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = UserSerializer

    permission_classes = [
        IsAuthenticated,
        IsTaskAdmin
    ]

    def get_queryset(self):

        return CustomUser.objects.filter(
            role=CustomUser.Role.USER
        ).order_by('-date_joined')

    # Deactivate user
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):

        user = self.get_object()

        if not user.is_active:

            return Response({
                'message': 'User is already inactive.'
            })

        user.is_active = False

        user.save(
            update_fields=['is_active']
        )

        # Revoke all existing JWT sessions
        AuthTokenSession.objects.filter(
            user=user,
            revoked_at__isnull=True
        ).update(
            revoked_at=timezone.now()
        )

        return Response({
            'message': f'{user.username} deactivated successfully.'
        })

    # Reactivate user
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):

        user = self.get_object()

        if user.is_active:

            return Response({
                'message': 'User is already active.'
            })

        user.is_active = True

        user.save(
            update_fields=['is_active']
        )

        return Response({
            'message': f'{user.username} activated successfully.'
        })
