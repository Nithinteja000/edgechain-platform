from django.db import models
from tasks.models import Task
import hashlib
import json
from datetime import datetime

class Block(models.Model):
    index = models.IntegerField(unique=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    task = models.OneToOneField(Task, on_delete=models.SET_NULL, null=True, blank=True, related_name='block')
    data = models.JSONField(default=dict)
    previous_hash = models.CharField(max_length=256)
    hash = models.CharField(max_length=256)
    nonce = models.IntegerField(default=0)
    validator_node = models.CharField(max_length=100, default='Node-1')
    is_verified = models.BooleanField(default=False)
    consensus_method = models.CharField(max_length=50, default='PBFT')

    def calculate_hash(self):
        block_string = json.dumps({
            'index': self.index,
            'timestamp': str(self.timestamp),
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def __str__(self):
        return f"Block #{self.index} | Hash: {self.hash[:16]}..."

class PBFTConsensus(models.Model):
    STATUS_CHOICES = [
        ('pre_prepare', 'Pre-Prepare'),
        ('prepare', 'Prepare'),
        ('commit', 'Commit'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='consensus_rounds')
    round_number = models.IntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pre_prepare')
    total_nodes = models.IntegerField(default=4)
    votes_received = models.IntegerField(default=0)
    consensus_time_ms = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"PBFT Round {self.round_number} for Block #{self.block.index}"