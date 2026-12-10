from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from tasks.models import Task


class MonitoringTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(username='monuser', password='Password123!', role='user')
        self.other = CustomUser.objects.create_user(username='otheruser', password='Password123!', role='user')
        self.admin = CustomUser.objects.create_superuser(username='monadmin', email='mona@e.com', password='Password123!', role='admin')
        Task.objects.create(user=self.user, title='User Task', task_type='sensor_data', status='completed', latency_ms=20.0)
        Task.objects.create(user=self.other, title='Other Task', task_type='navigation', status='completed', latency_ms=40.0)

    def test_dashboard_scopes_tasks_by_role(self):
        self.client.force_login(self.user)
        res_user = self.client.get(reverse('monitoring:dashboard'))
        self.assertEqual(res_user.status_code, 200)
        self.assertEqual(res_user.context['task_stats']['total'], 1)

        self.client.force_login(self.admin)
        res_admin = self.client.get(reverse('monitoring:dashboard'))
        self.assertEqual(res_admin.status_code, 200)
        self.assertEqual(res_admin.context['task_stats']['total'], 2)

    def test_kpi_report_requires_admin(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse('monitoring:kpi_report')), reverse('monitoring:dashboard'))

        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('monitoring:kpi_report')).status_code, 200)
