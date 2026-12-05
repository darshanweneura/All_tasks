
from rest_framework import serializers

from tasks.models import Task
from accounts.models import CustomUser


def is_task_admin(user):

    return (
        user.role == CustomUser.Role.ADMIN
        or user.is_superuser
    )


class TaskSerializer(serializers.ModelSerializer):

    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.filter(
            role=CustomUser.Role.USER,
            is_active=True
        ),
        required=False
    )

    assigned_to_username = serializers.CharField(
        source='assigned_to.username',
        read_only=True
    )

    created_by_username = serializers.CharField(
        source='created_by.username',
        read_only=True,
        allow_null=True
    )

    class Meta:

        model = Task

        fields = [
            'id',
            'task_name',
            'description',
            'assigned_to',
            'assigned_to_username',
            'created_by',
            'created_by_username',
            'status',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_by',
            'created_by_username',
            'created_at',
            'updated_at',
        ]

    def get_fields(self):

        fields = super().get_fields()

        request = self.context.get('request')

        if request and not is_task_admin(request.user):

            # Normal users cannot change task assignment
            fields['assigned_to'].read_only = True

        return fields

    def validate(self, attrs):

        request = self.context.get('request')

        if request:

            admin = is_task_admin(request.user)

            if not admin and 'assigned_to' in self.initial_data:

                raise serializers.ValidationError({
                    'assigned_to': 'Users cannot assign tasks to other users.'
                })

            if (
                admin
                and self.instance is None
                and 'assigned_to' not in attrs
            ):

                raise serializers.ValidationError({
                    'assigned_to': 'Admin must select a user.'
                })

        return attrs

    def create(self, validated_data):

        request = self.context['request']

        if not is_task_admin(request.user):

            validated_data['assigned_to'] = request.user

        validated_data['created_by'] = request.user

        return super().create(validated_data)
