import json
import random

from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from accounts.decorators import admin_required
from .models import Block, PBFTConsensus


@login_required
def blockchain_ledger(request):
    blocks = list(Block.objects.all().order_by('index'))
    total_blocks = len(blocks)
    verified_blocks = sum(1 for b in blocks if b.is_verified)

    chain_valid = True
    prev_hash = '0' * 64
    for b in blocks:
        if b.previous_hash != prev_hash or b.hash != b.calculate_hash():
            chain_valid = False
        prev_hash = b.hash

    return render(request, 'blockchain/ledger.html', {
        'blocks':          blocks,
        'total_blocks':    total_blocks,
        'verified_blocks': verified_blocks,
        'chain_valid':     chain_valid,
    })


@login_required
def block_detail(request, pk):
    block            = get_object_or_404(Block, pk=pk)
    consensus_rounds = block.consensus_rounds.all()
    hash_valid       = block.hash == block.calculate_hash()
    return render(request, 'blockchain/block_detail.html', {
        'blk':              block,
        'consensus_rounds': consensus_rounds,
        'block_data_json':  json.dumps(block.data, indent=2),
        'hash_valid':       hash_valid,
    })


@admin_required
def pbft_dashboard(request):
    consensus_list = PBFTConsensus.objects.all().order_by('-created_at')[:50]

    completed = PBFTConsensus.objects.filter(
        status='completed', consensus_time_ms__isnull=False
    )
    avg_time = 0
    if completed.exists():
        times    = list(completed.values_list('consensus_time_ms', flat=True))
        avg_time = round(sum(times) / len(times), 2)

    stats = {
        'total':     PBFTConsensus.objects.count(),
        'completed': PBFTConsensus.objects.filter(status='completed').count(),
        'failed':    PBFTConsensus.objects.filter(status='failed').count(),
        'avg_time':  avg_time,
    }

    return render(request, 'blockchain/pbft.html', {
        'consensus_list': consensus_list,
        'stats':          stats,
    })


def create_block_for_task(task):
    """Called from signals — atomically creates a block + PBFT record for a completed task."""
    for attempt in range(5):
        try:
            with transaction.atomic():
                existing = Block.objects.filter(task=task).first()
                if existing is not None:
                    return existing

                last_block = Block.objects.select_for_update().order_by('-index').first()
                prev_hash = last_block.hash if last_block else '0' * 64
                new_index = (last_block.index + 1) if last_block else 1

                nonce = random.randint(1000, 9999)
                data = {
                    'task_id':    task.id,
                    'user':       task.user.username,
                    'task_type':  task.task_type,
                    'status':     task.status,
                    'latency_ms': task.latency_ms,
                    'encryption': task.encryption_method,
                    'zkp':        task.zkp_enabled,
                    'abe':        task.abe_enabled,
                }

                block = Block.objects.create(
                    index=new_index,
                    task=task,
                    data=data,
                    previous_hash=prev_hash,
                    hash='',
                    nonce=nonce,
                    validator_node=f'Node-{random.randint(1, 4)}',
                    consensus_method='PBFT',
                    is_verified=True,
                )
                block.hash = block.calculate_hash()
                block.save(update_fields=['hash'])

                PBFTConsensus.objects.create(
                    block=block,
                    round_number=1,
                    status='completed',
                    total_nodes=4,
                    votes_received=3,
                    consensus_time_ms=round(random.uniform(20, 200), 2),
                    completed_at=timezone.now(),
                )

                return block
        except IntegrityError:
            if attempt == 4:
                raise