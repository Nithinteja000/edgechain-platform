from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
import json

from accounts.decorators import admin_required
from tasks.models import Task, EdgeServer
from edge_nodes.models import EdgeNode
from blockchain.models import Block, PBFTConsensus
from .models import PerformanceMetric


@login_required
def dashboard(request):
    # Task stats — admin sees all, user sees own
    if request.user.role == 'admin':
        tasks = Task.objects.all()
    else:
        tasks = Task.objects.filter(user=request.user)

    task_stats = {
        'total':      tasks.count(),
        'completed':  tasks.filter(status='completed').count(),
        'failed':     tasks.filter(status='failed').count(),
        'processing': tasks.filter(status='processing').count(),
        'pending':    tasks.filter(status='pending').count(),
    }

    success_rate = 0
    if task_stats['total'] > 0:
        success_rate = round((task_stats['completed'] / task_stats['total']) * 100, 1)

    avg_latency = tasks.filter(latency_ms__isnull=False).aggregate(
        Avg('latency_ms')
    )['latency_ms__avg']
    avg_latency = round(avg_latency or 0, 2)

    nodes = EdgeNode.objects.all()
    active_nodes = nodes.filter(status='active').count()

    blocks = Block.objects.all()
    consensus_list = PBFTConsensus.objects.filter(status='completed')
    avg_consensus = consensus_list.aggregate(
        Avg('consensus_time_ms')
    )['consensus_time_ms__avg']
    avg_consensus = round(avg_consensus or 0, 2)

    # Chart data
    task_types = tasks.values('task_type').annotate(count=Count('id'))
    chart_labels = [t['task_type'].replace('_', ' ').title() for t in task_types]
    chart_data   = [t['count'] for t in task_types]

    recent_tasks  = tasks.order_by('-submitted_at')[:5]
    recent_blocks = blocks.order_by('-index')[:5]

    return render(request, 'monitoring/dashboard.html', {
        'task_stats':    task_stats,
        'success_rate':  success_rate,
        'avg_latency':   avg_latency,
        'active_nodes':  active_nodes,
        'total_nodes':   nodes.count(),
        'total_blocks':  blocks.count(),
        'avg_consensus': avg_consensus,
        'chart_labels':  json.dumps(chart_labels),
        'chart_data':    json.dumps(chart_data),
        'recent_tasks':  recent_tasks,
        'recent_blocks': recent_blocks,
        'nodes':         nodes[:6],
    })


@admin_required
def kpi_report(request):
    if request.user.role == 'admin':
        tasks = Task.objects.filter(status='completed').order_by('-completed_at')
    else:
        tasks = Task.objects.filter(
            user=request.user, status='completed'
        ).order_by('-completed_at')

    nodes   = EdgeNode.objects.all()
    metrics = PerformanceMetric.objects.order_by('-timestamp')[:10]

    return render(request, 'monitoring/kpi_report.html', {
        'tasks':   tasks,
        'nodes':   nodes,
        'metrics': metrics,
    })