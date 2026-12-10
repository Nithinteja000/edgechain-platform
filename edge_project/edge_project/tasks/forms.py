from django import forms
from .models import Task

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'task_type', 'priority', 'payload_size', 'encryption_method', 'zkp_enabled', 'abe_enabled']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter task title'}),
            'task_type': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'payload_size': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'encryption_method': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('AES-256', 'AES-256'),
                ('RSA-2048', 'RSA-2048'),
                ('ECC-256', 'ECC-256'),
            ]),
            'zkp_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'abe_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }