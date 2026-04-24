from django.contrib.auth.models import Group, User
from django.test import RequestFactory, TestCase
from django.urls import reverse

from core.views import analytics_view


class PermissionBoundaryTests(TestCase):
    def setUp(self):
        self.billing_user = User.objects.create_user(username='billing_only', password='pass12345')
        billing_group = Group.objects.create(name='Billing')
        self.billing_user.groups.add(billing_group)
        self.factory = RequestFactory()

    def test_billing_user_cannot_access_shift_list(self):
        self.client.login(username='billing_only', password='pass12345')
        response = self.client.get(reverse('shift_list'))
        self.assertEqual(response.status_code, 403)

    def test_authenticated_user_can_access_analytics(self):
        request = self.factory.get(reverse('analytics'))
        request.user = self.billing_user
        response = analytics_view(request)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Accuracy Comparison Across System Modules', response.content)
        self.assertIn(b'Insurance Claim Tracking Interface', response.content)
