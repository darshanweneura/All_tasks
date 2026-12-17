
from django.db.models.signals import (
    pre_save,
    post_save,
    pre_delete,
)
from django.dispatch import receiver

from tasks.models import Task
from accounts.models import CustomUser

from .services import enqueue_event


# ==========================================
# TASK EVENT DATA
# ==========================================

def get_task_data(task):

    return {

        'task_id': task.pk,

        'task_name': task.task_name,

        'status': task.status,

        'assigned_to_id': task.assigned_to_id,

        'created_by_id': task.created_by_id,

        'created_at': (
            task.created_at.isoformat()
            if task.created_at else None
        ),

        'updated_at': (
            task.updated_at.isoformat()
            if task.updated_at else None
        ),

    }


# ==========================================
# BEFORE TASK SAVE
# ==========================================

@receiver(pre_save, sender=Task)
def capture_previous_task_state(
    sender,
    instance,
    **kwargs
):

    if not instance.pk:

        instance._previous_task_state = None

        return

    previous = Task.objects.filter(
        pk=instance.pk
    ).values(
        'status',
        'assigned_to_id'
    ).first()

    instance._previous_task_state = previous


# ==========================================
# AFTER TASK SAVE
# ==========================================

@receiver(post_save, sender=Task)
def task_saved(
    sender,
    instance,
    created,
    raw,
    **kwargs
):

    if raw:
        return

    data = get_task_data(instance)

    if created:

        enqueue_event(
            'task.created',
            data
        )

        return

    previous = getattr(
        instance,
        '_previous_task_state',
        None
    )

    # General task update
    enqueue_event(
        'task.updated',
        data
    )

    if not previous:
        return

    # Task completed
    if (
        previous['status'] != Task.Status.COMPLETED
        and instance.status == Task.Status.COMPLETED
    ):

        enqueue_event(
            'task.completed',
            data
        )

    # Task assigned to another user
    if (
        previous['assigned_to_id']
        != instance.assigned_to_id
    ):

        enqueue_event(
            'task.assigned',
            data
        )


# ==========================================
# BEFORE TASK DELETE
# ==========================================

@receiver(pre_delete, sender=Task)
def task_deleted(
    sender,
    instance,
    **kwargs
):

    enqueue_event(
        'task.deleted',
        get_task_data(instance)
    )


# ==========================================
# USER EVENT DATA
# ==========================================

def get_user_data(user):

    return {

        'user_id': user.pk,

        'username': user.username,

        'role': user.role,

        'is_active': user.is_active,

    }


# ==========================================
# BEFORE USER SAVE
# ==========================================

@receiver(pre_save, sender=CustomUser)
def capture_previous_user_state(
    sender,
    instance,
    **kwargs
):

    if not instance.pk:

        instance._previous_is_active = None

        return

    previous = CustomUser.objects.filter(
        pk=instance.pk
    ).values(
        'is_active'
    ).first()

    instance._previous_is_active = (
        previous['is_active']
        if previous else None
    )


# ==========================================
# AFTER USER SAVE
# ==========================================

@receiver(post_save, sender=CustomUser)
def user_saved(
    sender,
    instance,
    created,
    raw,
    **kwargs
):

    if raw:
        return

    data = get_user_data(instance)

    if created:

        enqueue_event(
            'user.registered',
            data
        )

        return

    previous = getattr(
        instance,
        '_previous_is_active',
        None
    )

    if previous is None:
        return

    if previous and not instance.is_active:

        enqueue_event(
            'user.deactivated',
            data
        )

    elif not previous and instance.is_active:

        enqueue_event(
            'user.activated',
            data
        )
