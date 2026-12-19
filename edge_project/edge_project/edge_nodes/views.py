from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import random
from accounts.decorators import admin_required
from .models import EdgeNode


@admin_required
def node_list(request):
    nodes = EdgeNode.objects.all()
    stats = {
        'total': nodes.count(),
        'active': nodes.filter(status='active').count(),
        'idle': nodes.filter(status='idle').count(),
        'offline': nodes.filter(status='offline').count(),
        'overloaded': nodes.filter(status='overloaded').count(),
    }
    return render(request, 'edge_nodes/node_list.html', {'nodes': nodes, 'stats': stats})


@admin_required
def node_detail(request, pk):
    node = get_object_or_404(EdgeNode, pk=pk)
    allocations = node.allocations.filter(is_active=True)
    return render(request, 'edge_nodes/node_detail.html', {
        'node': node,
        'allocations': allocations,
    })


@require_POST
@login_required
def node_update_load(request, pk):
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    node = get_object_or_404(EdgeNode, pk=pk)
    node.cpu_usage = round(random.uniform(10, 95), 1)
    node.ram_usage = round(random.uniform(20, 90), 1)
    node.energy_consumption_w = round(random.uniform(100, 500), 1)
    if node.cpu_usage > 85:
        node.status = 'overloaded'
    elif node.cpu_usage > 20:
        node.status = 'active'
    else:
        node.status = 'idle'
    node.save()
    return JsonResponse({
        'status': 'updated',
        'node_status': node.status,
        'cpu': node.cpu_usage,
        'ram': node.ram_usage,
        'energy': node.energy_consumption_w,
    })