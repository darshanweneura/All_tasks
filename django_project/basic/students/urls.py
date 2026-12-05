
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [

    # Registration
    path('register/', views.register, name='register'),

    # Login
    path('login/', views.user_login, name='login'),

    # Dashboard
    path('home/', views.home, name='home'),

    # Logout
    path('logout/', views.user_logout, name='logout'),

    # Forgot password - request email
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='students/forgot_password.html',
            email_template_name='students/password_reset_email.html',
            subject_template_name='students/password_reset_subject.txt',
            success_url='/students/forgot-password/done/'
        ),
        name='password_reset'
    ),

    # Email sent confirmation
    path(
        'forgot-password/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='students/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Reset password from email link
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='students/password_reset_confirm.html',
            success_url='/students/reset/done/'
        ),
        name='password_reset_confirm'
    ),

    # Password reset complete
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='students/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]



from django.urls import path
from django.contrib.auth import views as auth_views
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from . import views

urlpatterns = [

    # Existing HTML pages
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('home/', views.home, name='home'),
    path('logout/', views.user_logout, name='logout'),

    # Existing password reset routes
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='students/forgot_password.html'
        ),
        name='password_reset'
    ),

    # JWT APIs
    path(
        'api/login/',
        views.JWTLoginView.as_view(),
        name='jwt_login'
    ),

    path(
        'api/logout/',
        views.JWTLogoutView.as_view(),
        name='jwt_logout'
    ),

    path(
        'api/profile/',
        views.ProtectedProfileView.as_view(),
        name='jwt_profile'
    ),

    path(
        'api/token/refresh/',
        TokenRefreshView.as_view(),
        name='jwt_refresh'
    ),

    path(
        'api/token/verify/',
        TokenVerifyView.as_view(),
        name='jwt_verify'
    ),
]
