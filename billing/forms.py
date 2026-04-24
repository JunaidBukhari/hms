from django import forms

from .models import InsuranceClaim, Invoice


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = [
            'patient',
            'consultation_fee',
            'diagnostics_fee',
            'treatment_fee',
            'medication_fee',
            'status',
            'notes',
        ]
        widgets = {'notes': forms.Textarea(attrs={'rows': 3})}


class InsuranceClaimForm(forms.ModelForm):
    class Meta:
        model = InsuranceClaim
        fields = ['provider', 'status', 'submission_date', 'rejection_reason', 'notes']
        widgets = {
            'submission_date': forms.DateInput(attrs={'type': 'date'}),
            'rejection_reason': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
