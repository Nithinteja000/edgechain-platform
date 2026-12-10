from django.db import models

class EdgeNode(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('idle', 'Idle'),
        ('overloaded', 'Overloaded'),
        ('offline', 'Offline'),
    ]
    name = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField()
    location = models.CharField(max_length=150)
    cpu_cores = models.IntegerField(default=8)
    ram_gb = models.FloatField(default=16.0)
    storage_gb = models.FloatField(default=500.0)
    cpu_usage = models.FloatField(default=0.0)
    ram_usage = models.FloatField(default=0.0)
    network_bandwidth_mbps = models.FloatField(default=1000.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='idle')
    tasks_processed = models.IntegerField(default=0)
    uptime_hours = models.FloatField(default=0.0)
    energy_consumption_w = models.FloatField(default=0.0)
    last_heartbeat = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} | {self.location} | {self.status}"

class ResourceAllocation(models.Model):
    node = models.ForeignKey(EdgeNode, on_delete=models.CASCADE, related_name='allocations')
    allocated_cpu = models.FloatField()
    allocated_ram = models.FloatField()
    allocation_time = models.DateTimeField(auto_now_add=True)
    released_time = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    task_reference = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"Allocation for {self.node.name}"