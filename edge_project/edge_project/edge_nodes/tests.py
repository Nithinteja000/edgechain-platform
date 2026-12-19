from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from .models import EdgeNode


class EdgeNodesTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(username='euser', password='Password123!', role='user')
        self.admin = CustomUser.objects.create_superuser(username='eadmin', email='ea@e.com', password='Password123!', role='admin')
        self.node = EdgeNode.objects.create(name='Node-Test', ip_address='10.0.0.1', location='Zone A')

    def test_node_views_require_admin(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse('edge_nodes:node_list')), reverse('monitoring:dashboard'))
        self.assertRedirects(self.client.get(reverse('edge_nodes:node_detail', args=[self.node.pk])), reverse('monitoring:dashboard'))

        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('edge_nodes:node_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('edge_nodes:node_detail', args=[self.node.pk])).status_code, 200)

    def test_update_load_requires_post_and_admin(self):
        url = reverse('edge_nodes:update_load', args=[self.node.pk])
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(url).status_code, 405)
        res = self.client.post(url)
        self.assertEqual(res.status_code, 200)
        payload = res.json()
        self.assertEqual(payload['status'], 'updated')
        self.assertIn('energy', payload)
        self.assertIn('node_status', payload)

        self.client.force_login(self.user)
        self.assertEqual(self.client.post(url).status_code, 403)
