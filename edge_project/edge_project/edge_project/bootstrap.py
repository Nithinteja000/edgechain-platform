from datetime import timedelta
from pathlib import Path
import random
import threading

from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.utils import timezone

_init_lock = threading.Lock()
_initialized = False


def _seed_demo_data() -> None:
    """Populate initial demo users, edge infrastructure, tasks, blocks, and services."""
    from accounts.models import CustomUser
    from blockchain.models import Block, PBFTConsensus
    from edge_nodes.models import EdgeNode
    from microservices.models import DeploymentLog, MicroService
    from monitoring.models import PerformanceMetric
    from tasks.models import EdgeServer, Task

    if CustomUser.objects.exists():
        return

    rng = random.Random(42)

    CustomUser.objects.create_superuser(
        username='admin',
        email='admin@edgechain.com',
        password=None,
        role='admin',
    )
    user1 = CustomUser.objects.create_user(
        username='user1',
        email='user1@vehicle.com',
        password=None,
        role='user',
        vehicle_id='VH-1001',
        device_type='Autonomous Car',
    )
    extra_users = [user1]
    for idx, device in enumerate(['IoT Sensor', 'Drone', 'Smart Camera'], start=2):
        extra_users.append(
            CustomUser.objects.create_user(
                username=f'user{idx}',
                email=f'user{idx}@vehicle.com',
                password=None,
                role='user',
                vehicle_id=f'VH-100{idx}',
                device_type=device,
            )
        )

    servers = [
        EdgeServer.objects.create(name='EdgeNode-Alpha', ip_address='192.168.1.10', location='Zone A - Downtown', current_load=28.4),
        EdgeServer.objects.create(name='EdgeNode-Beta', ip_address='192.168.1.11', location='Zone B - Highway', current_load=41.2),
        EdgeServer.objects.create(name='EdgeNode-Gamma', ip_address='192.168.1.12', location='Zone C - Industrial', current_load=63.0),
        EdgeServer.objects.create(name='EdgeNode-Delta', ip_address='192.168.1.13', location='Zone D - Airport', current_load=19.5),
    ]

    node_specs = [
        ('Node-Alpha', '10.0.0.1', 'Data Center A', 16, 32, 500, 'active'),
        ('Node-Beta', '10.0.0.2', 'Data Center B', 8, 16, 256, 'active'),
        ('Node-Gamma', '10.0.0.3', 'Highway Tower 1', 4, 8, 256, 'active'),
        ('Node-Delta', '10.0.0.4', 'Airport Hub', 12, 24, 1000, 'idle'),
        ('Node-Epsilon', '10.0.0.5', 'Industrial Zone', 8, 16, 500, 'overloaded'),
        ('Node-Zeta', '10.0.0.6', 'Smart City Core', 32, 64, 1000, 'offline'),
    ]
    for name, ip, loc, cores, ram, storage, status in node_specs:
        EdgeNode.objects.create(
            name=name,
            ip_address=ip,
            location=loc,
            cpu_cores=cores,
            ram_gb=ram,
            storage_gb=storage,
            cpu_usage=round(rng.uniform(12, 92), 1),
            ram_usage=round(rng.uniform(18, 86), 1),
            network_bandwidth_mbps=1000,
            status=status,
            tasks_processed=rng.randint(80, 420),
            uptime_hours=round(rng.uniform(200, 4800), 1),
            energy_consumption_w=round(rng.uniform(95, 390), 1),
        )

    task_specs = [
        ('LiDAR Frame Segmentation', 'image_processing', 'high', 'completed', 'AES-256'),
        ('Intersection Traffic Telemetry', 'sensor_data', 'medium', 'completed', 'AES-256'),
        ('Route Hazard Prediction', 'ml_inference', 'critical', 'completed', 'ECC-256'),
        ('Fleet Telemetry Aggregation', 'data_analysis', 'low', 'completed', 'RSA-2048'),
        ('Aerial Corridor Stream', 'video_streaming', 'high', 'completed', 'AES-256'),
        ('Dynamic Waypoint Rerouting', 'navigation', 'critical', 'completed', 'ECC-256'),
        ('Thermal Anomaly Scan', 'image_processing', 'medium', 'completed', 'AES-256'),
        ('V2X Signal Batch Sync', 'sensor_data', 'medium', 'pending', 'AES-256'),
        ('Object Tracking Inference', 'ml_inference', 'high', 'processing', 'ECC-256'),
        ('Edge Cache Rebalance', 'data_analysis', 'low', 'failed', 'RSA-2048'),
    ]
    now = timezone.now()
    prev_hash = '0' * 64
    block_idx = 1
    for i, (title, t_type, priority, status, enc) in enumerate(task_specs):
        owner = user1 if (i < 6 or i in (7, 9)) else extra_users[i % len(extra_users)]
        srv = servers[i % len(servers)]
        latency = round(rng.uniform(12.0, 95.0), 2) if status == 'completed' else None
        task = Task.objects.create(
            user=owner,
            edge_server=srv,
            title=title,
            task_type=t_type,
            priority=priority,
            status='processing' if status == 'completed' else status,
            payload_size=round(rng.uniform(1.5, 32.0), 2),
            encryption_method=enc,
            zkp_enabled=True,
            abe_enabled=(i % 2 == 0),
            latency_ms=latency,
            result_summary=f'Task processed on {srv.name}.' if status == 'completed' else '',
            error_message='Node timeout.' if status == 'failed' else '',
        )
        if status == 'completed':
            task.status = 'completed'
            task.started_at = now - timedelta(minutes=30 - i, seconds=15)
            task.completed_at = now - timedelta(minutes=30 - i)
            task.save(update_fields=['status', 'started_at', 'completed_at'])
            if not Block.objects.filter(task=task).exists():
                block = Block.objects.create(
                    index=block_idx,
                    task=task,
                    data={'task_id': task.id, 'user': owner.username, 'task_type': t_type, 'latency_ms': latency},
                    previous_hash=prev_hash,
                    hash='',
                    nonce=rng.randint(1000, 9999),
                    validator_node=f'Node-{(block_idx % 4) + 1}',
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
                    consensus_time_ms=round(rng.uniform(22, 140), 2),
                    completed_at=now,
                )
            block_idx += 1

    services = [
        ('task-processor', 'edgechain/task-processor:1.2.0', '1.2.0', 'running', 'Handles task scheduling and offloading'),
        ('zkp-validator', 'edgechain/zkp-service:2.0.1', '2.0.1', 'running', 'Zero-Knowledge Proof validation service'),
        ('blockchain-node', 'edgechain/blockchain:3.1.0', '3.1.0', 'running', 'Blockchain ledger management'),
        ('pbft-consensus', 'edgechain/pbft:1.0.5', '1.0.5', 'running', 'PBFT consensus engine'),
        ('encryption-engine', 'edgechain/crypto:2.2.0', '2.2.0', 'stopped', 'ABE and AES encryption service'),
        ('monitoring-agent', 'edgechain/monitor:1.1.0', '1.1.0', 'running', 'System metrics collection agent'),
    ]
    for name, image, version, status, desc in services:
        svc = MicroService.objects.create(
            name=name,
            image=image,
            version=version,
            status=status,
            description=desc,
            replicas=2,
            desired_replicas=2,
            namespace='edgechain',
            port=8080,
        )
        DeploymentLog.objects.create(
            service=svc,
            action='START' if status == 'running' else 'STOP',
            message=f'Initialized {name} ({status}).',
            performed_by='system',
            success=True,
        )

    for _ in range(6):
        PerformanceMetric.objects.create(
            avg_latency_ms=round(rng.uniform(24, 95), 2),
            task_success_rate=round(rng.uniform(88, 98), 2),
            total_tasks=rng.randint(120, 420),
            energy_consumption_kwh=round(rng.uniform(2.0, 7.5), 3),
            consensus_time_ms=round(rng.uniform(35, 160), 2),
            active_nodes=4,
            network_throughput_mbps=round(rng.uniform(250, 820), 1),
        )


def ensure_demo_database() -> None:
    """Ensure the ephemeral Vercel SQLite database is migrated and seeded once per container."""
    global _initialized
    db_path = Path(settings.DATABASES['default']['NAME'])
    if _initialized and db_path.exists():
        return

    with _init_lock:
        if _initialized and db_path.exists():
            return
        db_path.parent.mkdir(parents=True, exist_ok=True)
        existing_tables = connection.introspection.table_names()
        if 'accounts_customuser' not in existing_tables:
            call_command('migrate', interactive=False, verbosity=0)
        _seed_demo_data()
        _initialized = True


class VercelDemoDatabaseMiddleware:
    """Auto-initialize the fallback SQLite database on Vercel when no external DB is configured."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, 'VERCEL_SQLITE_FALLBACK', False):
            ensure_demo_database()
        return self.get_response(request)
