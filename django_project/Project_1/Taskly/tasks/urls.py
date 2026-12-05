
from django.urls import path
from . import views


urlpatterns = [

    # All tasks
    path(
        '',
        views.task_list,
        name='task_list'
    ),

    # Create task
    path(
        'create/',
        views.task_create,
        name='task_create'
    ),

    # Task details
    path(
        '<int:pk>/',
        views.task_detail,
        name='task_detail'
    ),

    # Update task
    path(
        '<int:pk>/edit/',
        views.task_update,
        name='task_update'
    ),

    # Delete task
    path(
        '<int:pk>/delete/',
        views.task_delete,
        name='task_delete'
    ),

]
