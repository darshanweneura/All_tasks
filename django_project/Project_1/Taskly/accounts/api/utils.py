
from django.conf import settings

from accounts.authentication import (
    ACCESS_COOKIE_NAME,
    REFRESH_COOKIE_NAME,
    ACCESS_TOKEN_LIFETIME,
    REFRESH_TOKEN_LIFETIME,
)


def set_api_auth_cookies(response, tokens):

    response.set_cookie(
        ACCESS_COOKIE_NAME,
        tokens['access'],
        max_age=int(ACCESS_TOKEN_LIFETIME.total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        samesite='Lax',
        path='/'
    )

    response.set_cookie(
        REFRESH_COOKIE_NAME,
        tokens['refresh'],
        max_age=int(REFRESH_TOKEN_LIFETIME.total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        samesite='Lax',
        path='/'
    )

    return response


def clear_api_auth_cookies(response):

    response.delete_cookie(
        ACCESS_COOKIE_NAME,
        path='/',
        samesite='Lax'
    )

    response.delete_cookie(
        REFRESH_COOKIE_NAME,
        path='/',
        samesite='Lax'
    )

    # Remove the older refresh cookie from Lesson 4
    response.delete_cookie(
        REFRESH_COOKIE_NAME,
        path='/accounts/',
        samesite='Lax'
    )

    return response
