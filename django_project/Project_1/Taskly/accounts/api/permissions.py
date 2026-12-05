
from rest_framework.permissions import BasePermission


class IsTaskAdmin(BasePermission):

    message = "Only Admin users can access this resource."

    def has_permission(self, request, view):

        user = request.user

        return (
            user.is_authenticated
            and (
                user.role == 'ADMIN'
                or user.is_superuser
            )
        )
