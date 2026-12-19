from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from tasks.models import Task
from .models import Block
from .views import create_block_for_task


class BlockchainTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(username='buser', password='Password123!', role='user')
        self.admin = CustomUser.objects.create_superuser(username='badmin', email='ba@e.com', password='Password123!', role='admin')

    def test_block_hash_matches_calculate_hash(self):
        task = Task.objects.create(user=self.user, title='Verify Block', task_type='ml_inference', status='processing')
        task.status = 'completed'
        task.latency_ms = 25.5
        task.save()
        block = Block.objects.get(task=task)
        self.assertEqual(block.hash, block.calculate_hash())

        task2 = Task.objects.create(user=self.user, title='Verify Block 2', task_type='sensor_data', status='completed')
        block2 = create_block_for_task(task2)
        self.assertEqual(block2.previous_hash, block.hash)
        self.assertEqual(block2.hash, block2.calculate_hash())

    def test_pbft_dashboard_requires_admin(self):
        self.client.force_login(self.user)
        res_user = self.client.get(reverse('blockchain:pbft'))
        self.assertRedirects(res_user, reverse('monitoring:dashboard'))

        self.client.force_login(self.admin)
        res_admin = self.client.get(reverse('blockchain:pbft'))
        self.assertEqual(res_admin.status_code, 200)

    def test_ledger_and_block_detail_verify_chain_integrity(self):
        task = Task.objects.create(user=self.user, title='Chain Check', task_type='navigation', status='processing')
        task.status = 'completed'
        task.latency_ms = 18.0
        task.save()
        block = Block.objects.get(task=task)

        self.client.force_login(self.user)
        ledger_res = self.client.get(reverse('blockchain:ledger'))
        self.assertEqual(ledger_res.status_code, 200)
        self.assertTrue(ledger_res.context['chain_valid'])

        detail_res = self.client.get(reverse('blockchain:block_detail', args=[block.pk]))
        self.assertEqual(detail_res.status_code, 200)
        self.assertTrue(detail_res.context['hash_valid'])
        self.assertContains(detail_res, f'Block #{block.index}')
        self.assertContains(detail_res, block.hash)
        self.assertContains(detail_res, 'SHA-256 Match')

        # Repeated calls for the same task stay idempotent without IntegrityError
        same_block = create_block_for_task(task)
        self.assertEqual(same_block.pk, block.pk)
