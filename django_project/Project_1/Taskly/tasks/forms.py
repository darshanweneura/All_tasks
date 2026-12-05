
from django import forms
from accounts.models import CustomUser

from .models import Task


class TaskForm(forms.ModelForm):

    class Meta:
        model = Task

        fields = [
            'task_name',
            'description',
            'status',
        ]

        widgets = {
            'task_name': forms.TextInput(attrs={
                'placeholder': 'Enter task name',
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Enter task description',
                'rows': 4,
            }),

            'status': forms.Select(),
        }


class AdminTaskForm(TaskForm):

    assigned_to = forms.ModelChoiceField(
        queryset=CustomUser.objects.none(),
        label='Assign Task To',
        empty_label='Select a user'
    )

    class Meta(TaskForm.Meta):
        fields = [
            'task_name',
            'description',
            'status',
            'assigned_to',
        ]

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['assigned_to'].queryset = (
            CustomUser.objects.filter(
                role=CustomUser.Role.USER,
                is_active=True
            ).order_by('username')
        )
