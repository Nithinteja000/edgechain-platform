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
