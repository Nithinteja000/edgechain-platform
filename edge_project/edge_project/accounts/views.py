from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .decorators import admin_required
from .forms import RegisterForm, LoginForm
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

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.role == 'admin':
                return redirect('monitoring:dashboard')
            return redirect('tasks:task_list')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})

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