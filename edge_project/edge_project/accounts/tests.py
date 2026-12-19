from django.test import TestCase
from django.urls import reverse

from .models import CustomUser
from tasks.models import Task


class AccountsTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='regularuser',
            email='user@example.com',
            password='StrongPassword123!',
            role='user',
            vehicle_id='VH-1001',
            device_type='Autonomous Car',
        )
        self.admin = CustomUser.objects.create_superuser(
            username='adminuser',
            email='admin@example.com',
            password='StrongPassword123!',
            role='admin',
        )

    def test_register_creates_regular_user_only(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'newdriver',
            'email': 'driver@example.com',
            'vehicle_id': 'VH-2002',
            'device_type': 'Drone',
            'password1': 'ComplexPass987!',
            'password2': 'ComplexPass987!',
        })
        self.assertRedirects(response, reverse('accounts:login'))
        created = CustomUser.objects.get(username='newdriver')
        self.assertEqual(created.role, 'user')

    def test_login_redirect_by_role(self):
        get_page = self.client.get(reverse('accounts:login'))
        self.assertEqual(get_page.status_code, 200)
        self.assertContains(get_page, 'value="user"')
        self.assertContains(get_page, 'value="admin"')
        self.assertNotContains(get_page, 'name="password"')

        res_user = self.client.post(reverse('accounts:login'), {'role': 'user'})
        self.assertRedirects(res_user, reverse('tasks:task_list'))
        self.client.logout()

        res_admin = self.client.post(reverse('accounts:login'), {'role': 'admin'})
        self.assertRedirects(res_admin, reverse('monitoring:dashboard'))

    def test_profile_shows_accurate_task_counts(self):
        Task.objects.create(user=self.user, title='Done Task', task_type='sensor_data', status='completed')
        Task.objects.create(user=self.user, title='Queued Task', task_type='sensor_data', status='pending')

        self.client.force_login(self.user)
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['completed_count'], 1)
        self.assertEqual(response.context['pending_count'], 1)

    def test_manage_users_requires_admin(self):
        self.client.force_login(self.user)
        res_user = self.client.get(reverse('accounts:manage_users'))
        self.assertRedirects(res_user, reverse('monitoring:dashboard'))

        self.client.force_login(self.admin)
        res_admin = self.client.get(reverse('accounts:manage_users'))
        self.assertEqual(res_admin.status_code, 200)

    def test_seed_demo_data_populates_on_empty_db(self):
        from edge_project.bootstrap import _seed_demo_data
        from tasks.models import Task
        from edge_nodes.models import EdgeNode
        from microservices.models import MicroService
        from blockchain.models import Block

        CustomUser.objects.all().delete()
        _seed_demo_data()
        self.assertTrue(CustomUser.objects.filter(username='admin', role='admin').exists())
        self.assertTrue(CustomUser.objects.filter(username='user1', role='user').exists())
        self.assertGreater(EdgeNode.objects.count(), 0)
        self.assertGreater(Task.objects.count(), 0)
        self.assertGreater(Block.objects.count(), 0)
        self.assertGreater(MicroService.objects.count(), 0)
