
from django.middleware.csrf import CsrfViewMiddleware

from rest_framework.authentication import (
    BaseAuthentication,
    get_authorization_header,
)
from rest_framework.exceptions import (
    AuthenticationFailed,
    PermissionDenied,
)

from accounts.authentication import (
    ACCESS_COOKIE_NAME,
    get_user_from_access_token,
)


# CSRF validation
class CSRFCheck(CsrfViewMiddleware):

    def _reject(self, request, reason):
        return reason


def enforce_csrf(request):

    check = CSRFCheck(lambda request: None)

    check.process_request(request)

    reason = check.process_view(
        request,
        lambda request: None,
        (),
        {}
    )

    if reason:
        raise PermissionDenied(
            'CSRF validation failed. Provide a valid CSRF token.'
        )


# Custom JWT Authentication
class TasklyJWTAuthentication(BaseAuthentication):

    def authenticate(self, request):

        auth_header = get_authorization_header(request).split()

        token_from_cookie = False

        if auth_header:

            if (
                len(auth_header) != 2
                or auth_header[0].lower() != b'bearer'
            ):
                raise AuthenticationFailed(
                    'Invalid authorization header.'
                )

            token = auth_header[1].decode('utf-8')

        else:

            token = request.COOKIES.get(
                ACCESS_COOKIE_NAME
            )

            token_from_cookie = bool(token)

        if not token:
            return None

        try:
            user, session = get_user_from_access_token(token)

        except (ValueError, UnicodeDecodeError) as error:
            raise AuthenticationFailed(
                'Invalid or expired access token.'
            ) from error

        # Cookie-based authentication requires CSRF
        # protection for POST, PATCH, PUT and DELETE.
        if token_from_cookie and request.method not in (
            'GET', 'HEAD', 'OPTIONS', 'TRACE'
        ):

            enforce_csrf(request._request)

        return user, session

    def authenticate_header(self, request):
        return 'Bearer'
