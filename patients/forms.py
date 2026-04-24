from django import forms

from scheduling.models import StaffMember

from .models import Patient


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        exclude = ('created_at',)
        widgets = {
            'medical_history': forms.Textarea(attrs={'rows': 3}),
            'treatment_history': forms.Textarea(attrs={'rows': 3}),
            'prescription': forms.Textarea(attrs={'rows': 3}),
            'admission_date': forms.DateInput(attrs={'type': 'date'}),
            'discharge_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assigned_doctor'].queryset = StaffMember.objects.filter(role='Doctor', is_active=True)
