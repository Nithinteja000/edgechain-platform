import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Task

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Task)
def create_blockchain_block(sender, instance, created, **kwargs):
    if not created and instance.status == 'completed':
        from blockchain.views import create_block_for_task
        from blockchain.models import Block
        if not Block.objects.filter(task=instance).exists():
            try:
                create_block_for_task(instance)
            except Exception:
                logger.exception("Failed to create blockchain block for task %s", instance.pk)