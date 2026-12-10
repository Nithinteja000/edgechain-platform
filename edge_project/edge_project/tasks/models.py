from django.db import models
from accounts.models import CustomUser

class EdgeServer(models.Model):
    name = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField()
    location = models.CharField(max_length=100)
    cpu_capacity = models.FloatField(default=100.0)
    memory_capacity = models.FloatField(default=8192.0)
    current_load = models.FloatField(default=0.0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.ip_address})"

class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    TASK_TYPE_CHOICES = [
        ('image_processing', 'Image Processing'),
        ('data_analysis', 'Data Analysis'),
        ('ml_inference', 'ML Inference'),
        ('video_streaming', 'Video Streaming'),
        ('sensor_data', 'Sensor Data Processing'),
        ('navigation', 'Navigation Computation'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='tasks')
    edge_server = models.ForeignKey(EdgeServer, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    title = models.CharField(max_length=200)
    task_type = models.CharField(max_length=50, choices=TASK_TYPE_CHOICES)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payload_size = models.FloatField(default=0.0, help_text='MB')
    encryption_method = models.CharField(max_length=100, default='AES-256')
    zkp_enabled = models.BooleanField(default=True)
    abe_enabled = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    latency_ms = models.FloatField(null=True, blank=True)
    result_summary = models.TextField(blank=True)
    error_message = models.TextField(blank=True)

    def __str__(self):
        return f"Task #{self.id} - {self.title} [{self.status}]"

    def processing_time(self):
        if self.started_at and self.completed_at:
            delta = self.completed_at - self.started_at
            return round(delta.total_seconds() * 1000, 2)
        return None