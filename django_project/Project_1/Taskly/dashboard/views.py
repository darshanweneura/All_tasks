
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils import timezone

from accounts.models import CustomUser, AuthTokenSession
from tasks.models import Task


# Check Admin permissions
def is_admin(user):
    return (
        user.role == CustomUser.Role.ADMIN
        or user.is_superuser
    )


# ====================================
# USER DASHBOARD
# ====================================

@login_required
def user_dashboard(request):

    if request.user.role != CustomUser.Role.USER:
        return HttpResponseForbidden(
            "You cannot access the User Dashboard."
        )

    tasks = Task.objects.filter(
        assigned_to=request.user
    )

    total_count = tasks.count()

    pending_count = tasks.filter(
        status=Task.Status.PENDING
    ).count()

    process_count = tasks.filter(
        status=Task.Status.PROCESS
    ).count()

    completed_count = tasks.filter(
        status=Task.Status.COMPLETED
    ).count()

    if total_count:

        pending_percent = round(
            pending_count / total_count * 100
        )

        process_percent = round(
            process_count / total_count * 100
        )

        completed_percent = round(
            completed_count / total_count * 100
        )

    else:
        pending_percent = 0
        process_percent = 0
        completed_percent = 0

    recent_tasks = tasks.order_by(
        '-created_at'
    )[:5]

    context = {
        'total_count': total_count,
        'pending_count': pending_count,
        'process_count': process_count,
        'completed_count': completed_count,
        'pending_percent': pending_percent,
        'process_percent': process_percent,
        'completed_percent': completed_percent,
        'recent_tasks': recent_tasks,
    }

    return render(
        request,
        'dashboard/user_dashboard.html',
        context
    )


# ====================================
# ADMIN DASHBOARD
# ====================================

@login_required
def admin_dashboard(request):

    if not is_admin(request.user):
        return HttpResponseForbidden(
            "You are not authorized to access the Admin Dashboard."
        )

    users = CustomUser.objects.filter(
        role=CustomUser.Role.USER
    )

    tasks = Task.objects.select_related(
        'assigned_to',
        'created_by'
    )

    context = {

        # User statistics
        'total_users': users.count(),

        'active_users': users.filter(
            is_active=True
        ).count(),

        'inactive_users': users.filter(
            is_active=False
        ).count(),

        # Task statistics
        'total_tasks': tasks.count(),

        'pending_count': tasks.filter(
            status=Task.Status.PENDING
        ).count(),

        'process_count': tasks.filter(
            status=Task.Status.PROCESS
        ).count(),

        'completed_count': tasks.filter(
            status=Task.Status.COMPLETED
        ).count(),

        # Latest tasks
        'recent_tasks': tasks.order_by(
            '-created_at'
        )[:6],

        # Latest registered users
        'recent_users': users.order_by(
            '-date_joined'
        )[:5],
    }

    return render(
        request,
        'dashboard/admin_dashboard.html',
        context
    )


# ====================================
# ADMIN - USER MANAGEMENT
# ====================================

@login_required
def admin_user_list(request):

    if not is_admin(request.user):
        return HttpResponseForbidden(
            "You are not authorized to view users."
        )

    users = CustomUser.objects.filter(
        role=CustomUser.Role.USER
    ).order_by('-date_joined')

    context = {
        'users': users,
    }

    return render(
        request,
        'dashboard/admin_user_list.html',
        context
    )


# ====================================
# ADMIN - DEACTIVATE USER
# ====================================

@login_required
@require_POST
def deactivate_user(request, pk):

    if not is_admin(request.user):
        return HttpResponseForbidden(
            "You are not authorized to deactivate users."
        )

    user = get_object_or_404(
        CustomUser,
        pk=pk,
        role=CustomUser.Role.USER
    )

    if user.pk == request.user.pk:
        messages.error(
            request,
            "You cannot deactivate your own account."
        )

        return redirect('admin_user_list')

    if user.is_active:

        user.is_active = False

        user.save(
            update_fields=['is_active']
        )

        # Revoke existing JWT sessions
        AuthTokenSession.objects.filter(
            user=user,
            revoked_at__isnull=True
        ).update(
            revoked_at=timezone.now()
        )

        messages.success(
            request,
            f"User {user.username} has been deactivated."
        )

    else:

        messages.info(
            request,
            f"User {user.username} is already inactive."
        )

    return redirect('admin_user_list')
