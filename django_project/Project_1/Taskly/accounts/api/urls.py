
from django.urls import path, include
from rest_framework.routers import SimpleRouter


from .views import (
    CSRFCookieAPIView,
    RegisterAPIView,
    LoginAPIView,
    RefreshAPIView,
    LogoutAPIView,
    CurrentUserAPIView,
)

from .views_users import AdminUserViewSet

router = SimpleRouter()

router.register(
    'users',
    AdminUserViewSet,
    basename='api-users'
)


urlpatterns = [

    path(
        'auth/csrf/',
        CSRFCookieAPIView.as_view()
    ),

    path(
        'auth/register/',
        RegisterAPIView.as_view()
    ),

    path(
        'auth/login/',
        LoginAPIView.as_view()
    ),

    path(
        'auth/refresh/',
        RefreshAPIView.as_view()
    ),

    path(
        'auth/logout/',
        LogoutAPIView.as_view()
    ),

    path(
        'auth/me/',
        CurrentUserAPIView.as_view()
    ),

    path('', include(router.urls)),

]
