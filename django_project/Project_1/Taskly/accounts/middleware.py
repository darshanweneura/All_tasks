
from django.contrib.auth.models import AnonymousUser

from .authentication import (
    ACCESS_COOKIE_NAME,
    get_user_from_access_token,
)


class JWTAuthenticationMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        request.jwt_session = None

        # Keep Django admin authentication separate
        if request.path.startswith('/admin/'):
            return self.get_response(request)

        # Default user
        request.user = AnonymousUser()

        token = request.COOKIES.get(
            ACCESS_COOKIE_NAME
        )

        if token:

            try:
                user, session = get_user_from_access_token(
                    token
                )

                request.user = user
                request.jwt_session = session

            except ValueError:
                request.user = AnonymousUser()

        return self.get_response(request)
