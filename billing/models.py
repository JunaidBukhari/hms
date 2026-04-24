from django.db import models
from patients.models import Patient

class Invoice(models.Model):
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Issued', 'Issued'),
        ('Paid', 'Paid'),
        ('Cancelled', 'Cancelled'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=30, unique=True, null=True, blank=True)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    diagnostics_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    treatment_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    medication_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Issued')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV-{Invoice.objects.count() + 1:05d}"
        self.total_amount = (
            self.consultation_fee + self.diagnostics_fee + self.treatment_fee + self.medication_fee
        )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice_number} - {self.patient}"


class InsuranceClaim(models.Model):
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Submitted', 'Submitted'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    invoice = models.OneToOneField(Invoice, on_delete=models.CASCADE, related_name='claim')
    provider = models.CharField(max_length=100)
    claim_number = models.CharField(max_length=30, unique=True, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft')
    submission_date = models.DateField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.claim_number:
            self.claim_number = f"CLM-{InsuranceClaim.objects.count() + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.claim_number} - {self.invoice.invoice_number}"
