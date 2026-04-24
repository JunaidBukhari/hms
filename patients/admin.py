from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('mrn', 'first_name', 'last_name', 'admission_status', 'department', 'assigned_doctor')
    search_fields = ('mrn', 'first_name', 'last_name', 'diagnosis', 'insurance_number')
