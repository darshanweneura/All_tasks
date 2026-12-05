
from django.urls import path
from . import views

urlpatterns = [

    # User Dashboard
    path(
        '',
        views.user_dashboard,
        name='user_dashboard'
    ),

    # Admin Dashboard
    path(
        'dashboard/admin/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    # Admin User Management
    path(
        'dashboard/users/',
        views.admin_user_list,
        name='admin_user_list'
    ),

    # Deactivate User
    path(
        'dashboard/users/<int:pk>/deactivate/',
        views.deactivate_user,
        name='deactivate_user'
    ),

]
