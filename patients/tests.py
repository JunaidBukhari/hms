from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from .models import Patient


class PatientTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='doctor', password='pass12345')
        perms = Permission.objects.filter(codename__in=['view_patient', 'add_patient', 'change_patient'])
        self.user.user_permissions.add(*perms)
        self.client.login(username='doctor', password='pass12345')

    def test_patient_save_generates_mrn(self):
        patient = Patient.objects.create(first_name='Sara', last_name='Demo', age=30, gender='Female')
        self.assertTrue(patient.mrn.startswith('MRN-'))

    def test_patient_create_view(self):
        response = self.client.post(
            reverse('patient_create'),
            {
                'first_name': 'Ali',
                'last_name': 'Khan',
                'age': 42,
                'gender': 'Male',
                'phone': '03001234567',
                'admission_status': 'Outpatient',
                'department': 'Emergency',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Patient.objects.count(), 1)
