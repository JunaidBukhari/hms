from django.db import models
from patients.models import Patient

class VitalReading(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    heart_rate = models.PositiveIntegerField()
    systolic_bp = models.PositiveIntegerField(default=120)
    diastolic_bp = models.PositiveIntegerField(default=80)
    oxygen_saturation = models.PositiveIntegerField()
    temperature = models.DecimalField(max_digits=4, decimal_places=1)
    alert = models.BooleanField(default=False)
    source = models.CharField(max_length=50, default='manual')
    recorded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.alert = (
            self.heart_rate > 120 or
            self.oxygen_saturation < 90 or
            self.temperature > 38.5 or
            self.systolic_bp > 160
        )
        super().save(*args, **kwargs)

    @property
    def blood_pressure(self):
        return f"{self.systolic_bp}/{self.diastolic_bp}"

    def __str__(self):
        return f"{self.patient} @ {self.recorded_at}"
