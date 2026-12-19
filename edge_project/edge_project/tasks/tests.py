from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from blockchain.models import Block, PBFTConsensus
from .models import EdgeServer, Task


class TasksTests(TestCase):
    def setUp(self):
        self.user1 = CustomUser.objects.create_user(username='u1', password='Password123!', role='user')
        self.user2 = CustomUser.objects.create_user(username='u2', password='Password123!', role='user')
        self.admin = CustomUser.objects.create_superuser(username='adm', email='a@e.com', password='Password123!', role='admin')
        self.busy_server = EdgeServer.objects.create(name='BusyServer', ip_address='192.168.1.10', location='Zone A', current_load=80.0)
        self.free_server = EdgeServer.objects.create(name='FreeServer', ip_address='192.168.1.11', location='Zone B', current_load=15.0)

    def test_submit_task_assigns_lowest_load_server_and_creates_block(self):
        self.client.force_login(self.user1)
        response = self.client.post(reverse('tasks:task_submit'), {
            'title': 'Route Optimization',
            'task_type': 'navigation',
            'priority': 'high',
            'payload_size': '12.5',
            'encryption_method': 'AES-256',
            'zkp_enabled': True,
            'abe_enabled': False,
        })
        task = Task.objects.get(title='Route Optimization')
        self.assertRedirects(response, reverse('tasks:task_detail', args=[task.pk]))
        self.assertEqual(task.edge_server, self.free_server)
        self.assertEqual(task.status, 'completed')
        self.assertIsNotNone(task.latency_ms)

        block = Block.objects.get(task=task)
        self.assertEqual(block.hash, block.calculate_hash())
        self.assertTrue(PBFTConsensus.objects.filter(block=block, status='completed').exists())

    def test_task_detail_and_status_enforce_ownership(self):
        task = Task.objects.create(user=self.user1, title='Private Task', task_type='data_analysis', status='pending')

        self.client.force_login(self.user2)
        self.assertEqual(self.client.get(reverse('tasks:task_detail', args=[task.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('tasks:task_status', args=[task.pk])).status_code, 404)

        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('tasks:task_detail', args=[task.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('tasks:task_status', args=[task.pk])).status_code, 200)

    def test_task_filter_and_retry_completes_and_creates_block(self):
        failed_task = Task.objects.create(
            user=self.user1,
            title='Timed Out Task',
            task_type='sensor_data',
            status='failed',
            error_message='Node timeout.',
        )
        Task.objects.create(user=self.user1, title='Completed Task', task_type='navigation', status='completed')

        self.client.force_login(self.user1)
        filtered = self.client.get(reverse('tasks:task_list') + '?status=failed')
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(filtered.context['tasks'].count(), 1)

        res = self.client.post(reverse('tasks:task_retry', args=[failed_task.pk]))
        self.assertRedirects(res, reverse('tasks:task_detail', args=[failed_task.pk]))
        failed_task.refresh_from_db()
        self.assertEqual(failed_task.status, 'completed')
        self.assertEqual(failed_task.error_message, '')
        self.assertTrue(Block.objects.filter(task=failed_task).exists())
