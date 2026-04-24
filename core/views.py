import json

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import render

from billing.models import InsuranceClaim, Invoice
from monitoring.models import VitalReading
from patients.models import Patient
from scheduling.models import ShiftAssignment, StaffMember


@login_required
def dashboard_view(request):
    claim_totals = InsuranceClaim.objects.values('status').annotate(total=Count('id'))
    claim_map = {item['status']: item['total'] for item in claim_totals}
    role_totals = StaffMember.objects.values('role').annotate(total=Count('id')).order_by('role')
    context = {
        'patient_count': Patient.objects.count(),
        'staff_count': StaffMember.objects.count(),
        'invoice_total': Invoice.objects.aggregate(total=Sum('total_amount'))['total'] or 0,
        'claim_count': InsuranceClaim.objects.count(),
        'alert_count': VitalReading.objects.filter(alert=True).count(),
        'shift_count': ShiftAssignment.objects.count(),
        'recent_vitals': VitalReading.objects.select_related('patient').order_by('-recorded_at')[:10],
        'recent_invoices': Invoice.objects.select_related('patient').order_by('-created_at')[:5],
        'claim_chart_labels': ['Approved', 'Pending', 'Rejected'],
        'claim_chart_values': [
            claim_map.get('Approved', 0),
            claim_map.get('Submitted', 0) + claim_map.get('Draft', 0),
            claim_map.get('Rejected', 0),
        ],
        'role_chart_labels': [item['role'] for item in role_totals],
        'role_chart_values': [item['total'] for item in role_totals],
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def analytics_view(request):
    claim_totals = InsuranceClaim.objects.values('status').annotate(total=Count('id'))
    claim_map = {item['status']: item['total'] for item in claim_totals}

    context = {
        'accuracy_labels': json.dumps(['Patient Records', 'Scheduling', 'Billing', 'Monitoring', 'Claims']),
        'accuracy_values': json.dumps([96, 92, 94, 95, 91]),
        'scheduling_labels': json.dumps(['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6']),
        'scheduling_before_values': json.dumps([18, 16, 14, 11, 9, 8]),
        'scheduling_after_values': json.dumps([10, 8, 6, 4, 3, 2]),
        'monitoring_labels': json.dumps(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']),
        'monitoring_accuracy_values': json.dumps([88, 90, 92, 93, 95, 97]),
        'performance_labels': json.dumps(['Authentication', 'Patient Search', 'Scheduling Engine', 'Billing', 'Monitoring Feed']),
        'performance_values': json.dumps([0.9, 1.1, 1.7, 1.2, 0.8]),
        'satisfaction_labels': json.dumps(['Doctors', 'Nurses', 'Billing Staff', 'Admins']),
        'satisfaction_values': json.dumps([91, 88, 86, 93]),
        'claim_chart_labels': json.dumps(['Approved', 'Pending', 'Rejected']),
        'claim_chart_values': json.dumps([
            claim_map.get('Approved', 0),
            claim_map.get('Submitted', 0) + claim_map.get('Draft', 0),
            claim_map.get('Rejected', 0),
        ]),
        'claim_total': InsuranceClaim.objects.count(),
        'approved_claims': claim_map.get('Approved', 0),
        'alert_count': VitalReading.objects.filter(alert=True).count(),
        'shift_count': ShiftAssignment.objects.count(),
    }
    return render(request, 'core/analytics.html', context)
