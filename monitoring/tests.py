from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient

from .models import VitalReading


class MonitoringTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='nurse', password='pass12345')
        perms = Permission.objects.filter(codename__in=['view_vitalreading', 'add_vitalreading'])
        self.user.user_permissions.add(*perms)
        self.client.login(username='nurse', password='pass12345')
        self.patient = Patient.objects.create(first_name='Alert', last_name='Patient', age=50, gender='Female')

    def test_alert_generation(self):
        reading = VitalReading.objects.create(
            patient=self.patient,
            heart_rate=130,
            systolic_bp=170,
            diastolic_bp=90,
            oxygen_saturation=85,
            temperature=39.0,
        )
        self.assertTrue(reading.alert)

    def test_monitoring_feed_returns_json(self):
        VitalReading.objects.create(
            patient=self.patient,
            heart_rate=90,
            systolic_bp=120,
            diastolic_bp=80,
            oxygen_saturation=98,
            temperature=36.8,
        )
        response = self.client.get(reverse('monitoring_feed'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('readings', response.json())
