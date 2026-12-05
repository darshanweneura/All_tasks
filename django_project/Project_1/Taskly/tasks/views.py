
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from accounts.models import CustomUser

from .models import Task
from .forms import TaskForm, AdminTaskForm


# Check whether logged-in user is Admin
def is_task_admin(user):

    return (
        user.role == CustomUser.Role.ADMIN
        or user.is_superuser
    )


# Get tasks accessible to current user
def get_visible_tasks(user):

    tasks = Task.objects.select_related(
        'assigned_to',
        'created_by'
    )

    if is_task_admin(user):
        return tasks

    return tasks.filter(
        assigned_to=user
    )


# 1. Task List

@login_required
def task_list(request):

    tasks = get_visible_tasks(request.user)

    context = {
        'tasks': tasks,
        'total_count': tasks.count(),

        'pending_count': tasks.filter(
            status=Task.Status.PENDING
        ).count(),

        'process_count': tasks.filter(
            status=Task.Status.PROCESS
        ).count(),

        'completed_count': tasks.filter(
            status=Task.Status.COMPLETED
        ).count(),
    }

    return render(
        request,
        'tasks/task_list.html',
        context
    )


# 2. Task Detail
@login_required
def task_detail(request, pk):

    task = get_object_or_404(
        get_visible_tasks(request.user),
        pk=pk
    )

    return render(
        request,
        'tasks/task_detail.html',
        {'task': task}
    )


# 3. Create Task
@login_required
def task_create(request):

    admin = is_task_admin(request.user)

    FormClass = AdminTaskForm if admin else TaskForm

    form = FormClass(
        request.POST or None
    )

    if request.method == 'POST' and form.is_valid():

        task = form.save(commit=False)

        task.created_by = request.user

        if not admin:
            task.assigned_to = request.user

        task.save()

        messages.success(
            request,
            'Task created successfully!'
        )

        return redirect('task_list')

    return render(
        request,
        'tasks/task_form.html',
        {
            'form': form,
            'title': 'Create New Task'
        }
    )


# 4. Update Task
@login_required
def task_update(request, pk):

    task = get_object_or_404(
        get_visible_tasks(request.user),
        pk=pk
    )

    admin = is_task_admin(request.user)

    FormClass = AdminTaskForm if admin else TaskForm

    form = FormClass(
        request.POST or None,
        instance=task
    )

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Task updated successfully!'
        )

        return redirect(
            'task_detail',
            pk=task.pk
        )

    return render(
        request,
        'tasks/task_form.html',
        {
            'form': form,
            'title': 'Update Task'
        }
    )


# 5. Delete Task
@login_required
@require_http_methods(["GET", "POST"])
def task_delete(request, pk):

    task = get_object_or_404(
        get_visible_tasks(request.user),
        pk=pk
    )

    if request.method == 'POST':

        task.delete()

        messages.success(
            request,
            'Task deleted successfully!'
        )

        return redirect('task_list')

    return render(
        request,
        'tasks/task_confirm_delete.html',
        {'task': task}
    )
