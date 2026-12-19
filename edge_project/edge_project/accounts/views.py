from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from .decorators import admin_required
from .forms import RegisterForm
from .models import CustomUser

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'user'
            user.save()
            messages.success(request, 'Account created! Please log in.')
            return redirect('accounts:login')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

def _get_or_create_role_user(role):
    """Return an active user for the given role, creating a demo account if none exists."""
    preferred_username = 'admin' if role == 'admin' else 'user1'
    user = (
        CustomUser.objects.filter(username=preferred_username, role=role, is_active=True).first()
        or CustomUser.objects.filter(role=role, is_active=True).order_by('id').first()
    )
    if user is not None:
        return user

    username = preferred_username if not CustomUser.objects.filter(username=preferred_username).exists() else f'demo_{role}'
    try:
        if role == 'admin':
            return CustomUser.objects.create_superuser(
                username=username,
                email='admin@edgechain.com',
                password=None,
                role='admin',
            )
        return CustomUser.objects.create_user(
            username=username,
            email='user1@vehicle.com',
            password=None,
            role='user',
            vehicle_id='VH-1001',
            device_type='Autonomous Car',
        )
    except IntegrityError:
        return CustomUser.objects.filter(role=role, is_active=True).order_by('id').first()

def login_view(request):
    if request.method == 'POST':
        role = request.POST.get('role')
        if role in ('user', 'admin'):
            user = _get_or_create_role_user(role)
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            if role == 'admin':
                return redirect('monitoring:dashboard')
            return redirect('tasks:task_list')
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('accounts:login')

@login_required
def profile_view(request):
    user_tasks = request.user.tasks.all()
    return render(request, 'accounts/profile.html', {
        'user': request.user,
        'completed_count': user_tasks.filter(status='completed').count(),
        'pending_count': user_tasks.filter(status='pending').count(),
    })


@admin_required
def manage_users(request):
    users = CustomUser.objects.all().order_by('-created_at')
    return render(request, 'accounts/manage_users.html', {'users': users})