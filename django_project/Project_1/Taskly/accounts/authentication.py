import uuid
import jwt

from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from .models import AuthTokenSession


ACCESS_COOKIE_NAME = 'taskly_access'
REFRESH_COOKIE_NAME = 'taskly_refresh'

ACCESS_TOKEN_LIFETIME = timedelta(minutes=15)
REFRESH_TOKEN_LIFETIME = timedelta(minutes=5)

JWT_ISSUER = 'taskly'


def encode_token(payload):
    return jwt.encode(
        payload,
        settings.JWT_SIGNING_KEY,
        algorithm='HS256'
    )


def decode_token(token):

    try:
        return jwt.decode(
            token,
            settings.JWT_SIGNING_KEY,
            algorithms=['HS256'],
            issuer=JWT_ISSUER,
            options={
                'require': [
                    'exp', 'iat', 'sub',
                    'sid', 'type', 'iss'
                ]
            }
        )

    except jwt.PyJWTError as error:
        raise ValueError('Invalid or expired token.') from error


def build_token_pair(user, session):

    now = timezone.now()

    access_payload = {
        'iss': JWT_ISSUER,
        'sub': str(user.pk),
        'sid': str(session.session_id),
        'type': 'access',
        'iat': now,
        'exp': now + ACCESS_TOKEN_LIFETIME,
    }

    refresh_payload = {
        'iss': JWT_ISSUER,
        'sub': str(user.pk),
        'sid': str(session.session_id),
        'jti': str(session.refresh_jti),
        'type': 'refresh',
        'iat': now,
        'exp': now + REFRESH_TOKEN_LIFETIME,
    }

    return {
        'access': encode_token(access_payload),
        'refresh': encode_token(refresh_payload),
    }


def create_token_pair(user):

    now = timezone.now()

    session = AuthTokenSession.objects.create(
        user=user,
        expires_at=now + REFRESH_TOKEN_LIFETIME
    )

    return build_token_pair(user, session)


def get_user_from_access_token(token):

    payload = decode_token(token)

    if payload.get('type') != 'access':
        raise ValueError('Access token required.')

    User = get_user_model()

    try:
        user = User.objects.get(
            pk=payload['sub'],
            is_active=True
        )
    except (User.DoesNotExist, ValueError, TypeError) as error:
        raise ValueError('Invalid user.') from error

    session = AuthTokenSession.objects.filter(
        session_id=payload['sid'],
        user=user,
        revoked_at__isnull=True,
        expires_at__gt=timezone.now()
    ).first()

    if session is None:
        raise ValueError('Session expired or revoked.')

    return user, session


def rotate_refresh_token(token):

    payload = decode_token(token)

    if payload.get('type') != 'refresh' or not payload.get('jti'):
        raise ValueError('Refresh token required.')

    User = get_user_model()

    with transaction.atomic():

        session = AuthTokenSession.objects.select_for_update().filter(
            session_id=payload['sid'],
            user_id=payload['sub'],
            revoked_at__isnull=True,
            expires_at__gt=timezone.now()
        ).select_related('user').first()

        if session is None:
            raise ValueError('Session expired or revoked.')

        if not session.user.is_active:
            raise ValueError('User account is inactive.')

        if str(session.refresh_jti) != payload['jti']:
            raise ValueError('Refresh token already used.')

        session.refresh_jti = uuid.uuid4()
        session.expires_at = timezone.now() + REFRESH_TOKEN_LIFETIME

        session.save(
            update_fields=['refresh_jti', 'expires_at']
        )

        return build_token_pair(session.user, session)


def revoke_refresh_token(token):

    try:
        payload = decode_token(token)
    except ValueError:
        return

    if payload.get('type') != 'refresh' or not payload.get('jti'):
        return

    session = AuthTokenSession.objects.filter(
        session_id=payload['sid'],
        user_id=payload['sub'],
        revoked_at__isnull=True
    ).first()

    if session and str(session.refresh_jti) == payload['jti']:

        session.revoked_at = timezone.now()

        session.save(update_fields=['revoked_at'])
