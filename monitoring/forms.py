from django import forms
from .models import VitalReading

class VitalReadingForm(forms.ModelForm):
    class Meta:
        model = VitalReading
        fields = ['patient', 'heart_rate', 'systolic_bp', 'diastolic_bp', 'oxygen_saturation', 'temperature']
