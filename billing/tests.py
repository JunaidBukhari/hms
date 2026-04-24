from datetime import date
from decimal import Decimal

from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from patients.models import Patient

from .models import InsuranceClaim, Invoice


class BillingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='billing', password='pass12345')
        perms = Permission.objects.filter(codename__in=[
            'view_invoice', 'add_invoice', 'view_insuranceclaim', 'add_insuranceclaim', 'change_insuranceclaim',
        ])
        self.user.user_permissions.add(*perms)
        self.client.login(username='billing', password='pass12345')
        self.patient = Patient.objects.create(first_name='Test', last_name='Patient', age=25, gender='Male')

    def test_invoice_total_calculation(self):
        invoice = Invoice.objects.create(
            patient=self.patient,
            consultation_fee=Decimal('100'),
            diagnostics_fee=Decimal('25'),
            treatment_fee=Decimal('50'),
            medication_fee=Decimal('10'),
        )
        self.assertEqual(invoice.total_amount, Decimal('185'))
        self.assertTrue(invoice.invoice_number.startswith('INV-'))

    def test_claim_create_view(self):
        invoice = Invoice.objects.create(patient=self.patient)
        response = self.client.post(
            reverse('claim_create', args=[invoice.pk]),
            {
                'provider': 'CarePlus',
                'status': 'Submitted',
                'submission_date': date.today(),
                'rejection_reason': '',
                'notes': 'Submitted from test',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(InsuranceClaim.objects.count(), 1)
