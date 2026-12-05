
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle



from accounts.authentication import (
    create_token_pair,
    rotate_refresh_token,
    REFRESH_COOKIE_NAME,
)

from .authentication import enforce_csrf

from .serializers import (
    RegistrationSerializer,
    LoginSerializer,
    UserSerializer,
    ProfileSerializer,
)

from .utils import (
    set_api_auth_cookies,
    clear_api_auth_cookies,
)

# CSRF COOKIE API

@method_decorator(
    ensure_csrf_cookie,
    name='dispatch'
)
class CSRFCookieAPIView(APIView):

    authentication_classes = []

    permission_classes = [AllowAny]

    def get(self, request):

        return Response({
            'message': 'CSRF cookie is ready.'
        })

# REGISTRATION API

class RegisterAPIView(generics.CreateAPIView):

    serializer_class = RegistrationSerializer

    authentication_classes = []

    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = 'registration'

    def create(self, request, *args, **kwargs):

        enforce_csrf(request._request)

        return super().create(
            request,
            *args,
            **kwargs
        )

# LOGIN API

class LoginAPIView(APIView):

    authentication_classes = []

    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]

    throttle_scope = 'login'

    def post(self, request):

        # Protect login against login CSRF
        enforce_csrf(request._request)

        serializer = LoginSerializer(
            data=request.data,
            context={'request': request}
        )

        serializer.is_valid(
            raise_exception=True
        )

        user = serializer.validated_data['user']

        tokens = create_token_pair(user)

        response = Response({
            'message': 'Login successful.',
            'user': UserSerializer(user).data,
        })

        set_api_auth_cookies(
            response,
            tokens
        )

        return response

# REFRESH TOKEN API

class RefreshAPIView(APIView):

    authentication_classes = []

    permission_classes = [AllowAny]

    def post(self, request):

        # Refresh tokens are also sent in cookies
        enforce_csrf(request._request)

        refresh_token = request.COOKIES.get(
            REFRESH_COOKIE_NAME
        )

        if not refresh_token:

            return Response(
                {'error': 'Refresh token missing.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:

            tokens = rotate_refresh_token(
                refresh_token
            )

        except ValueError:

            response = Response(
                {'error': 'Invalid or expired refresh token.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

            clear_api_auth_cookies(response)

            return response

        response = Response({
            'message': 'Token refreshed successfully.'
        })

        set_api_auth_cookies(
            response,
            tokens
        )

        return response

# LOGOUT API

class LogoutAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        session = request.auth

        if session and session.revoked_at is None:

            session.revoked_at = timezone.now()

            session.save(
                update_fields=['revoked_at']
            )

        response = Response({
            'message': 'Logout successful.'
        })

        clear_api_auth_cookies(response)

        return response

# CURRENT USER PROFILE API

class CurrentUserAPIView(generics.RetrieveUpdateAPIView):

    serializer_class = ProfileSerializer

    permission_classes = [IsAuthenticated]

    def get_object(self):

        return self.request.user
