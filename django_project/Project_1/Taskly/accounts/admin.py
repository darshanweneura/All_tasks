
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'mobile_number',
        'age',
        'role',
        'is_staff',
        'is_active',
    )

    fieldsets = UserAdmin.fieldsets + (
        ('Taskly Information', {
            'fields': (
                'mobile_number',
                'age',
                'profile_photo',
                'role',
            )
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Taskly Information', {
            'classes': ('wide',),
            'fields': (
                'email',
                'mobile_number',
                'age',
                'profile_photo',
                'role',
            )
        }),
    )
