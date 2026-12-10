from django.db import models

class PerformanceMetric(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    avg_latency_ms = models.FloatField(default=0.0)
    task_success_rate = models.FloatField(default=0.0)
    total_tasks = models.IntegerField(default=0)
    energy_consumption_kwh = models.FloatField(default=0.0)
    consensus_time_ms = models.FloatField(default=0.0)
    active_nodes = models.IntegerField(default=0)
    network_throughput_mbps = models.FloatField(default=0.0)

    def __str__(self):
        return f"Metrics @ {self.timestamp}"