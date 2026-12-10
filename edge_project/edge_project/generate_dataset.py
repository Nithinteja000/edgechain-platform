import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edge_project.settings')
django.setup()

import random
import hashlib
import json
from django.utils import timezone
from datetime import timedelta
from faker import Faker

from accounts.models import CustomUser
from tasks.models import Task, EdgeServer
from edge_nodes.models import EdgeNode, ResourceAllocation
from blockchain.models import Block, PBFTConsensus
from microservices.models import MicroService, DeploymentLog
from monitoring.models import PerformanceMetric

fake = Faker()

print("🚀 Generating dataset...")

# --- ADMIN USER ---
if not CustomUser.objects.filter(username='admin').exists():
    admin = CustomUser.objects.create_superuser(
        username='admin',
        email='admin@edgechain.com',
        password='admin123',
        role='admin',
    )
    print("✅ Admin user created: admin / admin123")

# --- REGULAR USERS ---
users = []
for i in range(5):
    uname = f"user{i+1}"
    if not CustomUser.objects.filter(username=uname).exists():
        u = CustomUser.objects.create_user(
            username=uname,
            email=f"{uname}@vehicle.com",
            password='user1234',
            role='user',
            vehicle_id=f"VH-{random.randint(1000,9999)}",
            device_type=random.choice(['Autonomous Car', 'IoT Sensor', 'Drone', 'Mobile Device', 'Smart Camera']),
        )
        users.append(u)
print(f"✅ {len(users)} regular users created")

# --- EDGE SERVERS (for tasks) ---
server_data = [
    {'name': 'EdgeNode-Alpha', 'ip_address': '192.168.1.10', 'location': 'Zone A - Downtown'},
    {'name': 'EdgeNode-Beta', 'ip_address': '192.168.1.11', 'location': 'Zone B - Highway'},
    {'name': 'EdgeNode-Gamma', 'ip_address': '192.168.1.12', 'location': 'Zone C - Industrial'},
    {'name': 'EdgeNode-Delta', 'ip_address': '192.168.1.13', 'location': 'Zone D - Airport'},
]
servers = []
for s in server_data:
    obj, created = EdgeServer.objects.get_or_create(
        name=s['name'],
        defaults={**s, 'current_load': round(random.uniform(10, 80), 1)}
    )
    servers.append(obj)
print(f"✅ {len(servers)} edge servers created")

# --- EDGE NODES (detailed) ---
node_data = [
    {'name': 'Node-Alpha', 'ip_address': '10.0.0.1', 'location': 'Data Center A', 'cpu_cores': 16, 'ram_gb': 32},
    {'name': 'Node-Beta', 'ip_address': '10.0.0.2', 'location': 'Data Center B', 'cpu_cores': 8, 'ram_gb': 16},
    {'name': 'Node-Gamma', 'ip_address': '10.0.0.3', 'location': 'Highway Tower 1', 'cpu_cores': 4, 'ram_gb': 8},
    {'name': 'Node-Delta', 'ip_address': '10.0.0.4', 'location': 'Airport Hub', 'cpu_cores': 12, 'ram_gb': 24},
    {'name': 'Node-Epsilon', 'ip_address': '10.0.0.5', 'location': 'Industrial Zone', 'cpu_cores': 8, 'ram_gb': 16},
    {'name': 'Node-Zeta', 'ip_address': '10.0.0.6', 'location': 'Smart City Core', 'cpu_cores': 32, 'ram_gb': 64},
]
statuses = ['active', 'active', 'active', 'idle', 'overloaded', 'offline']
for i, nd in enumerate(node_data):
    node, created = EdgeNode.objects.get_or_create(
        name=nd['name'],
        defaults={
            **nd,
            'storage_gb': random.choice([256, 500, 1000]),
            'cpu_usage': round(random.uniform(5, 95), 1),
            'ram_usage': round(random.uniform(10, 90), 1),
            'network_bandwidth_mbps': random.choice([100, 500, 1000]),
            'status': statuses[i],
            'tasks_processed': random.randint(50, 500),
            'uptime_hours': round(random.uniform(100, 8760), 1),
            'energy_consumption_w': round(random.uniform(80, 450), 1),
        }
    )
print("✅ Edge nodes created")

# --- TASKS ---
all_users = list(CustomUser.objects.filter(role='user'))
if not all_users:
    all_users = list(CustomUser.objects.all())

task_types = ['image_processing', 'data_analysis', 'ml_inference', 'video_streaming', 'sensor_data', 'navigation']
priorities = ['low', 'medium', 'high', 'critical']
statuses_t = ['completed', 'completed', 'completed', 'failed', 'pending']
encryptions = ['AES-256', 'RSA-2048', 'ECC-256']

tasks_created = 0
for i in range(40):
    user = random.choice(all_users)
    server = random.choice(servers)
    status = random.choice(statuses_t)
    submitted = timezone.now() - timedelta(hours=random.randint(1, 72))
    task = Task.objects.create(
        user=user,
        edge_server=server,
        title=f"{random.choice(['Process', 'Analyze', 'Compute', 'Stream', 'Detect'])} {fake.word().title()} {random.randint(100,999)}",
        task_type=random.choice(task_types),
        priority=random.choice(priorities),
        status=status,
        payload_size=round(random.uniform(0.1, 50.0), 2),
        encryption_method=random.choice(encryptions),
        zkp_enabled=random.choice([True, True, False]),
        abe_enabled=random.choice([True, False, False]),
        submitted_at=submitted,
        latency_ms=round(random.uniform(5, 180), 2) if status == 'completed' else None,
        result_summary="Task processed successfully." if status == 'completed' else "",
        error_message="Node timeout." if status == 'failed' else "",
    )
    if status == 'completed':
        task.started_at = submitted + timedelta(milliseconds=10)
        task.completed_at = submitted + timedelta(milliseconds=task.latency_ms or 50)
        task.save()
    tasks_created += 1
print(f"✅ {tasks_created} tasks created")

# --- BLOCKCHAIN BLOCKS ---
completed_tasks = Task.objects.filter(status='completed')[:30]
prev_hash = '0' * 64
blocks_created = 0
for i, task in enumerate(completed_tasks):
    if not hasattr(task, 'block') or not Block.objects.filter(task=task).exists():
        block_data = {
            'task_id': task.id,
            'user': task.user.username,
            'task_type': task.task_type,
            'latency_ms': task.latency_ms,
            'encryption': task.encryption_method,
        }
        block = Block.objects.create(
            index=i+1,
            task=task,
            data=block_data,
            previous_hash=prev_hash,
            hash='',
            nonce=random.randint(1000, 9999),
            validator_node=f'Node-{random.randint(1,4)}',
            consensus_method='PBFT',
            is_verified=True,
        )
        block.hash = block.calculate_hash()
        block.save(update_fields=['hash'])
        prev_hash = block.hash
        PBFTConsensus.objects.create(
            block=block,
            round_number=1,
            status='completed',
            total_nodes=4,
            votes_received=3,
            consensus_time_ms=round(random.uniform(15, 250), 2),
            completed_at=timezone.now(),
        )
        blocks_created += 1
print(f"✅ {blocks_created} blockchain blocks created")

# --- MICROSERVICES ---
services_data = [
    {'name': 'task-processor', 'image': 'edgechain/task-processor:1.2.0', 'version': '1.2.0', 'status': 'running', 'description': 'Handles task scheduling and offloading'},
    {'name': 'zkp-validator', 'image': 'edgechain/zkp-service:2.0.1', 'version': '2.0.1', 'status': 'running', 'description': 'Zero-Knowledge Proof validation service'},
    {'name': 'blockchain-node', 'image': 'edgechain/blockchain:3.1.0', 'version': '3.1.0', 'status': 'running', 'description': 'Blockchain ledger management'},
    {'name': 'pbft-consensus', 'image': 'edgechain/pbft:1.0.5', 'version': '1.0.5', 'status': 'running', 'description': 'PBFT consensus engine'},
    {'name': 'encryption-engine', 'image': 'edgechain/crypto:2.2.0', 'version': '2.2.0', 'status': 'stopped', 'description': 'ABE and AES encryption service'},
    {'name': 'monitoring-agent', 'image': 'edgechain/monitor:1.1.0', 'version': '1.1.0', 'status': 'running', 'description': 'System metrics collection agent'},
    {'name': 'load-balancer', 'image': 'nginx/nginx:1.25.0', 'version': '1.25.0', 'status': 'running', 'description': 'Traffic load balancer'},
    {'name': 'auth-service', 'image': 'edgechain/auth:1.3.2', 'version': '1.3.2', 'status': 'error', 'description': 'Authentication and RBAC service'},
]
for svc in services_data:
    MicroService.objects.get_or_create(
        name=svc['name'],
        defaults={
            **svc,
            'replicas': random.randint(1, 3),
            'desired_replicas': 2,
            'namespace': 'edgechain',
            'cpu_request': '100m',
            'memory_request': '128Mi',
            'cpu_limit': '500m',
            'memory_limit': '512Mi',
            'port': random.choice([8080, 8081, 8082, 9000, 5000]),
        }
    )
print("✅ Microservices created")

# --- PERFORMANCE METRICS ---
for i in range(10):
    PerformanceMetric.objects.create(
        avg_latency_ms=round(random.uniform(20, 150), 2),
        task_success_rate=round(random.uniform(85, 99), 2),
        total_tasks=random.randint(100, 500),
        energy_consumption_kwh=round(random.uniform(1, 10), 3),
        consensus_time_ms=round(random.uniform(30, 200), 2),
        active_nodes=random.randint(3, 6),
        network_throughput_mbps=round(random.uniform(100, 900), 1),
    )
print("✅ Performance metrics created")

print("\n🎉 Dataset generation complete!")
print("=" * 40)
print("Login credentials:")
print("  Admin:  admin / admin123")
print("  User:   user1 / user1234")
print("=" * 40)