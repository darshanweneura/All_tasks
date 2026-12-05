
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.utils import timezone
from .forms import CustomUserCreationForm, LoginForm, PasswordRecoveryVerificationForm, ProfileUpdateForm
import hashlib
import hmac
import secrets
from datetime import timedelta
from django.core.cache import cache
from django.contrib.auth.forms import SetPasswordForm
from django.db import transaction
from django.utils import timezone
from accounts.models import CustomUser
from .models import (
    CustomUser,
    PasswordResetChallenge,
    AuthTokenSession,
)
from .authentication import (
    ACCESS_COOKIE_NAME,
    REFRESH_COOKIE_NAME,
    ACCESS_TOKEN_LIFETIME,
    REFRESH_TOKEN_LIFETIME,
    create_token_pair,
    rotate_refresh_token,
    revoke_refresh_token,
)



def password_reset_rate_limited(request):

    ip = request.META.get('REMOTE_ADDR', 'unknown')

    email = request.POST.get('email', '').strip().lower()

    mobile = request.POST.get('mobile_number', '').strip()

    keys = [
        hashlib.sha256(
            f"taskly:ip:{ip}".encode()
        ).hexdigest(),

        hashlib.sha256(
            f"taskly:identity:{ip}:{email}:{mobile}".encode()
        ).hexdigest(),
    ]

    keys = [
        f"taskly:password-reset:{key}"
        for key in keys
    ]

    # Allow a maximum of 5 attempts per 15 minutes
    if any(cache.get(key, 0) >= 5 for key in keys):
        return True

    for key in keys:
        if not cache.add(key, 1, timeout=900):
            cache.incr(key)

    return False

def forgot_password_view(request):

    form = PasswordRecoveryVerificationForm(
        request.POST or None
    )

    if request.method == 'POST':

        if password_reset_rate_limited(request):

            form.add_error(
                None,
                "Too many attempts. Please try again later."
            )

            return render(
                request,
                'accounts/forgot_password.html',
                {'form': form},
                status=429
            )

        if form.is_valid():

            email = form.cleaned_data['email']

            mobile = form.cleaned_data['mobile_number']

            # Verify both details against the same user
            user = CustomUser.objects.filter(
                email__iexact=email,
                mobile_number=mobile,
                is_active=True
            ).first()

            if user is None:

                form.add_error(
                    None,
                    "Email and mobile number do not match our records."
                )

            else:

                # Invalidate previous unused challenges
                PasswordResetChallenge.objects.filter(
                    user=user,
                    used_at__isnull=True
                ).update(
                    used_at=timezone.now()
                )

                # Generate a new secret challenge
                raw_token = secrets.token_urlsafe(32)

                token_hash = hashlib.sha256(
                    raw_token.encode()
                ).hexdigest()

                challenge = PasswordResetChallenge.objects.create(
                    user=user,
                    token_hash=token_hash,
                    expires_at=timezone.now() + timedelta(minutes=10)
                )

                # Store the secret in the server-side session
                request.session.cycle_key()

                request.session['password_reset_id'] = challenge.pk

                request.session['password_reset_token'] = raw_token

                request.session.set_expiry(600)

                return redirect('new_password')

    return render(
        request,
        'accounts/forgot_password.html',
        {'form': form}
    )




def set_auth_cookies(response, tokens):

    response.set_cookie(
        ACCESS_COOKIE_NAME,
        tokens['access'],
        max_age=int(ACCESS_TOKEN_LIFETIME.total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        samesite='Lax',
        path='/'
    )

    
    response.delete_cookie(
        REFRESH_COOKIE_NAME,
        path='/accounts/'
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



# Registration
def register_view(request):

    if request.method == 'POST':

        form = CustomUserCreationForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            user = form.save()

            messages.success(
                request,
                f'Welcome to Taskly, {user.username}!'
            )

            return redirect('login')

    else:
        form = CustomUserCreationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# Login
def login_view(request):

    if request.user.is_authenticated:
        return redirect('login_success')

    form = LoginForm(
        request=request,
        data=request.POST or None
    )

    if request.method == 'POST' and form.is_valid():

        tokens = create_token_pair(form.user)

        response = redirect('login_success')

        set_auth_cookies(response, tokens)

        return response

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


# Successful Login Page

@login_required
def login_success_view(request):

    if (request.user.role == CustomUser.Role.ADMIN
        or request.user.is_superuser):
        return redirect('admin_dashboard')

    return redirect('user_dashboard')



# Refresh JWT Tokens
@require_POST
def refresh_token_view(request):

    refresh_token = request.COOKIES.get(
        REFRESH_COOKIE_NAME
    )

    if not refresh_token:

        return JsonResponse(
            {'error': 'Refresh token missing.'},
            status=401
        )

    try:
        tokens = rotate_refresh_token(refresh_token)

    except ValueError:

        return JsonResponse(
            {'error': 'Invalid or expired refresh token.'},
            status=401
        )

    response = JsonResponse({
        'message': 'Tokens refreshed successfully.'
    })

    set_auth_cookies(response, tokens)

    return response


# Logout
@require_POST
def logout_view(request):

    # Get the refresh token
    refresh_token = request.COOKIES.get(
        REFRESH_COOKIE_NAME
    )

    # Revoke the refresh token session
    if refresh_token:
        revoke_refresh_token(refresh_token)

    # Also revoke the session identified by middleware
    jwt_session = getattr(
        request,
        'jwt_session',
        None
    )

    if jwt_session and jwt_session.revoked_at is None:

        jwt_session.revoked_at = timezone.now()

        jwt_session.save(
            update_fields=['revoked_at']
        )

    # Redirect to login
    response = redirect('login')

    # Delete access cookie
    response.delete_cookie(
        ACCESS_COOKIE_NAME,
        path='/',
        samesite='Lax'
    )

    # Delete refresh cookie
    response.delete_cookie(
        REFRESH_COOKIE_NAME,
        path='/',
        samesite='Lax'
    )

    response.delete_cookie(
        REFRESH_COOKIE_NAME,
        path='/accounts/'
    )

    return response


def get_valid_reset_challenge(request, lock=False):

    challenge_id = request.session.get('password_reset_id')

    raw_token = request.session.get('password_reset_token')

    if not challenge_id or not raw_token:
        return None

    queryset = PasswordResetChallenge.objects

    if lock:
        queryset = queryset.select_for_update()

    challenge = queryset.filter(
        pk=challenge_id,
        used_at__isnull=True,
        expires_at__gt=timezone.now()
    ).first()

    if challenge is None or not challenge.user.is_active:
        return None

    token_hash = hashlib.sha256(
        raw_token.encode()
    ).hexdigest()

    if not hmac.compare_digest(
        challenge.token_hash,
        token_hash
    ):
        return None

    return challenge


def new_password_view(request):

    challenge = get_valid_reset_challenge(request)

    if challenge is None:

        request.session.pop('password_reset_id', None)

        request.session.pop('password_reset_token', None)

        messages.error(
            request,
            "Your reset session is invalid or expired. Please verify again."
        )

        return redirect('forgot_password')

    # Django's built-in form validates password and confirmation
    form = SetPasswordForm(
        challenge.user,
        request.POST or None
    )

    if request.method == 'POST' and form.is_valid():

        completed = False

        with transaction.atomic():

            # Lock the challenge to prevent simultaneous reuse
            challenge = get_valid_reset_challenge(
                request,
                lock=True
            )

            if challenge is not None:

                user = challenge.user

                # Save the new hashed password
                user.set_password(
                    form.cleaned_data['new_password1']
                )

                user.save(update_fields=['password'])

                # Mark challenge as used
                challenge.used_at = timezone.now()

                challenge.save(update_fields=['used_at'])

                # Revoke every existing JWT session
                AuthTokenSession.objects.filter(
                    user=user,
                    revoked_at__isnull=True
                ).update(
                    revoked_at=timezone.now()
                )

                completed = True

        if not completed:

            request.session.pop('password_reset_id', None)

            request.session.pop('password_reset_token', None)

            messages.error(
                request,
                "Your reset challenge has expired or already been used."
            )

            return redirect('forgot_password')

        # Clear reset challenge from session
        request.session.pop('password_reset_id', None)

        request.session.pop('password_reset_token', None)

        messages.success(
            request,
            "Your password has been changed successfully. Please login."
        )

        response = redirect('login')

        # Remove previous authentication cookies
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

        response.delete_cookie(
            REFRESH_COOKIE_NAME,
            path='/accounts/',
            samesite='Lax'
        )

        return response

    return render(
        request,
        'accounts/reset_password.html',
        {'form': form}
    )


@login_required
def profile_view(request):

    return render(
        request,
        'accounts/profile.html',
        {
            'profile_user': request.user
        }
    )



@login_required
def profile_edit_view(request):

    form = ProfileUpdateForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user
    )

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Your profile has been updated successfully!'
        )

        return redirect('profile')

    return render(
        request,
        'accounts/profile_edit.html',
        {
            'form': form
        }
    )



@login_required
def admin_profile_detail_view(request, pk):

    if not (
        request.user.role == CustomUser.Role.ADMIN
        or request.user.is_superuser
    ):

        return HttpResponseForbidden(
            'Only Admin can view other users profiles.'
        )

    profile_user = get_object_or_404(
        CustomUser,
        pk=pk,
        role=CustomUser.Role.USER
    )

    return render(
        request,
        'accounts/admin_profile_detail.html',
        {
            'profile_user': profile_user
        }
    )
