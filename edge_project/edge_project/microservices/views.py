from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST
from accounts.decorators import admin_required
from .models import MicroService, DeploymentLog


@admin_required
def service_list(request):
    services = MicroService.objects.all()
    stats = {
        'total': services.count(),
        'running': services.filter(status='running').count(),
        'stopped': services.filter(status='stopped').count(),
        'error': services.filter(status='error').count(),
    }
    return render(request, 'microservices/service_list.html', {'services': services, 'stats': stats})


@admin_required
def service_detail(request, pk):
    service = get_object_or_404(MicroService, pk=pk)
    logs = service.logs.order_by('-timestamp')[:20]
    return render(request, 'microservices/service_detail.html', {'service': service, 'logs': logs})


@require_POST
@admin_required
def toggle_service(request, pk):
    with transaction.atomic():
        service = get_object_or_404(MicroService.objects.select_for_update(), pk=pk)
        if service.status == 'running':
            service.status = 'stopped'
            action = 'STOP'
            msg = f'Service {service.name} stopped.'
        else:
            service.status = 'running'
            action = 'START'
            msg = f'Service {service.name} started.'
        service.save()
        DeploymentLog.objects.create(
            service=service,
            action=action,
            message=msg,
            performed_by=request.user.username,
            success=True,
        )
    messages.success(request, msg)
    return redirect('microservices:service_list')