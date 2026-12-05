
from django.urls import path
from . import views

urlpatterns = [

    # Registration
    path(
        'register/',
        views.register_view,
        name='register'
    ),

    # Login
    path(
        'login/',
        views.login_view,
        name='login'
    ),

    # Logout
    path(
        'logout/',
        views.logout_view,
        name='logout'
    ),

    # Login success
    path(
        'login-success/',
        views.login_success_view,
        name='login_success'
    ),

    # JWT refresh
    path(
        'token/refresh/',
        views.refresh_token_view,
        name='refresh_token'
    ),

    # Forgot password
    path(
        'forgot-password/',
        views.forgot_password_view,
        name='forgot_password'
    ),

    # New password
    path(
        'new-password/',
        views.new_password_view,
        name='new_password'
    ),

    # User Profile
    path(
        'profile/',
        views.profile_view,
        name='profile'
    ),

    # Edit Own Profile
    path(
        'profile/edit/',
        views.profile_edit_view,
        name='profile_edit'
    ),

    # Admin - View Individual User Profile
    path(
        'profiles/<int:pk>/',
        views.admin_profile_detail_view,
        name='admin_profile_detail'
    ),


]
