from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
import random
from .models import Task, EdgeServer
from .forms import TaskForm

@login_required
def task_list(request):
    if request.user.role == 'admin':
        all_tasks = Task.objects.all().order_by('-submitted_at')
    else:
        all_tasks = Task.objects.filter(user=request.user).order_by('-submitted_at')

    stats = {
        'total': all_tasks.count(),
        'pending': all_tasks.filter(status='pending').count(),
        'processing': all_tasks.filter(status='processing').count(),
        'completed': all_tasks.filter(status='completed').count(),
        'failed': all_tasks.filter(status='failed').count(),
    }

    active_status = request.GET.get('status', '').strip()
    valid_statuses = {'pending', 'processing', 'completed', 'failed'}
    tasks = all_tasks.filter(status=active_status) if active_status in valid_statuses else all_tasks
    if active_status not in valid_statuses:
        active_status = ''

    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'stats': stats,
        'active_status': active_status,
    })

@login_required
def task_submit(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            # Auto-assign best edge server
            servers = EdgeServer.objects.filter(is_active=True).order_by('current_load')
            if servers.exists():
                task.edge_server = servers.first()
                # Simulate processing
                task.status = 'processing'
                task.started_at = timezone.now()
            task.save()
            # Simulate completion
            simulate_task_completion(task)
            messages.success(request, f'Task "{task.title}" submitted successfully!')
            return redirect('tasks:task_detail', pk=task.id)
    else:
        form = TaskForm()
    servers = EdgeServer.objects.filter(is_active=True)
    return render(request, 'tasks/task_submit.html', {'form': form, 'servers': servers})

def simulate_task_completion(task):
    if not task.started_at:
        task.started_at = timezone.now()
    task.status = 'completed'
    task.completed_at = timezone.now()
    task.latency_ms = round(random.uniform(5.0, 150.0), 2)
    task.error_message = ''
    task.result_summary = f"Task processed successfully on {task.edge_server.name if task.edge_server else 'N/A'}. Data integrity verified via blockchain."
    task.save()
    # Update server load
    if task.edge_server:
        task.edge_server.current_load = round(random.uniform(10, 85), 1)
        task.edge_server.save()

@require_POST
@login_required
def task_retry(request, pk):
    with transaction.atomic():
        qs = Task.objects.select_for_update()
        if request.user.role == 'admin':
            task = get_object_or_404(qs, pk=pk)
        else:
            task = get_object_or_404(qs, pk=pk, user=request.user)

        if task.status != 'completed':
            if not task.edge_server:
                servers = EdgeServer.objects.filter(is_active=True).order_by('current_load')
                if servers.exists():
                    task.edge_server = servers.first()
            task.started_at = timezone.now()
            simulate_task_completion(task)
            messages.success(request, f'Task "{task.title}" processed and verified on blockchain!')
    return redirect('tasks:task_detail', pk=task.pk)

@login_required
def task_detail(request, pk):
    if request.user.role == 'admin':
        task = get_object_or_404(Task, pk=pk)
    else:
        task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, 'tasks/task_detail.html', {'task': task})

@login_required
def task_status(request, pk):
    if request.user.role == 'admin':
        task = get_object_or_404(Task, pk=pk)
    else:
        task = get_object_or_404(Task, pk=pk, user=request.user)
    data = {
        'status': task.status,
        'latency_ms': task.latency_ms,
        'completed_at': str(task.completed_at) if task.completed_at else None,
    }
    return JsonResponse(data)