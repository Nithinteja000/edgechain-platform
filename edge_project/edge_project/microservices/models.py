from django.db import models

class MicroService(models.Model):
    STATUS_CHOICES = [
        ('running', 'Running'),
        ('stopped', 'Stopped'),
        ('deploying', 'Deploying'),
        ('error', 'Error'),
        ('pending', 'Pending'),
    ]
    name = models.CharField(max_length=100)
    image = models.CharField(max_length=200)
    version = models.CharField(max_length=50, default='1.0.0')
    replicas = models.IntegerField(default=1)
    desired_replicas = models.IntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    namespace = models.CharField(max_length=100, default='default')
    cpu_request = models.CharField(max_length=20, default='100m')
    memory_request = models.CharField(max_length=20, default='128Mi')
    cpu_limit = models.CharField(max_length=20, default='500m')
    memory_limit = models.CharField(max_length=20, default='512Mi')
    port = models.IntegerField(default=8080)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} v{self.version} [{self.status}]"

class DeploymentLog(models.Model):
    service = models.ForeignKey(MicroService, on_delete=models.CASCADE, related_name='logs')
    action = models.CharField(max_length=100)
    message = models.TextField()
    performed_by = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.service.name} - {self.action}"