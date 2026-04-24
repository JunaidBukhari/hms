from django.db import models


class Patient(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    ADMISSION_STATUS_CHOICES = [
        ('Outpatient', 'Outpatient'),
        ('Admitted', 'Admitted'),
        ('Discharged', 'Discharged'),
    ]

    mrn = models.CharField(max_length=20, unique=True, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    admission_status = models.CharField(max_length=20, choices=ADMISSION_STATUS_CHOICES, default='Outpatient')
    admission_date = models.DateField(null=True, blank=True)
    discharge_date = models.DateField(null=True, blank=True)
    assigned_doctor = models.ForeignKey(
        'scheduling.StaffMember',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='assigned_patients',
    )
    department = models.CharField(max_length=100, blank=True)
    ward = models.CharField(max_length=100, blank=True)
    bed = models.CharField(max_length=50, blank=True)
    diagnosis = models.CharField(max_length=255, blank=True)
    medical_history = models.TextField(blank=True)
    treatment_history = models.TextField(blank=True)
    prescription = models.TextField(blank=True)
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_number = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.mrn:
            self.mrn = f"MRN-{Patient.objects.count() + 1:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.mrn} - {self.first_name} {self.last_name}"
