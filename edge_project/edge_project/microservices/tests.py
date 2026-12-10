from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from .models import DeploymentLog, MicroService


class MicroservicesTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(username='muser', password='Password123!', role='user')
        self.admin = CustomUser.objects.create_superuser(username='madmin', email='ma@e.com', password='Password123!', role='admin')
        self.service = MicroService.objects.create(name='zkp-validator', image='edgechain/zkp:1.0.0', status='running')

    def test_microservice_views_require_admin(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse('microservices:service_list')), reverse('monitoring:dashboard'))
        self.assertRedirects(self.client.get(reverse('microservices:service_detail', args=[self.service.pk])), reverse('monitoring:dashboard'))

        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('microservices:service_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('microservices:service_detail', args=[self.service.pk])).status_code, 200)

    def test_toggle_service_requires_post_and_logs_action(self):
        url = reverse('microservices:toggle', args=[self.service.pk])
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(url).status_code, 405)

        response = self.client.post(url)
        self.assertRedirects(response, reverse('microservices:service_list'))
        self.service.refresh_from_db()
        self.assertEqual(self.service.status, 'stopped')
        self.assertTrue(DeploymentLog.objects.filter(service=self.service, action='STOP').exists())
