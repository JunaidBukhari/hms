from random import randint, uniform

from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponse
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator

from patients.models import Patient

from .forms import VitalReadingForm
from .models import VitalReading


def _reading_payload(reading):
    return {
        'patient': str(reading.patient),
        'heart_rate': reading.heart_rate,
        'blood_pressure': reading.blood_pressure,
        'oxygen_saturation': reading.oxygen_saturation,
        'temperature': str(reading.temperature),
        'alert': reading.alert,
        'recorded_at': reading.recorded_at.strftime('%Y-%m-%d %H:%M:%S'),
    }


@login_required
@permission_required('monitoring.view_vitalreading', raise_exception=True)
def monitoring_dashboard(request):
    patient_id = request.GET.get('patient')
    readings = VitalReading.objects.select_related('patient').order_by('-recorded_at')
    if patient_id:
        readings = readings.filter(patient_id=patient_id)
    if request.GET.get('export') == 'csv':
        return _readings_csv_response(readings)
    page_obj = Paginator(readings, 15).get_page(request.GET.get('page') or 1)
    alerts = readings.filter(alert=True)[:20]
    return render(
        request,
        'monitoring/dashboard.html',
        {
            'readings': page_obj.object_list,
            'page_obj': page_obj,
            'alerts': alerts,
            'patients': Patient.objects.order_by('first_name', 'last_name'),
            'patient_id': patient_id or '',
            'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Monitoring'}],
        },
    )


@login_required
@permission_required('monitoring.view_vitalreading', raise_exception=True)
def monitoring_feed(request):
    patient_id = request.GET.get('patient')
    readings = VitalReading.objects.select_related('patient').order_by('-recorded_at')
    if patient_id:
        readings = readings.filter(patient_id=patient_id)
    latest = [_reading_payload(reading) for reading in readings[:15]]
    alerts = [_reading_payload(reading) for reading in readings.filter(alert=True)[:10]]
    return JsonResponse({'readings': latest, 'alerts': alerts})


@login_required
@permission_required('monitoring.add_vitalreading', raise_exception=True)
def add_reading(request):
    form = VitalReadingForm(request.POST or None)
    if form.is_valid():
        reading = form.save(commit=False)
        reading.source = 'manual'
        reading.save()
        return redirect('monitoring_dashboard')
    return render(
        request,
        'monitoring/form.html',
        {'form': form, 'title': 'Add Vital Reading', 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Monitoring', 'url': '/monitoring/'}, {'label': 'Add Reading'}]},
    )


@login_required
@permission_required('monitoring.add_vitalreading', raise_exception=True)
def simulate_readings(request):
    if request.method == 'POST':
        for patient in Patient.objects.all()[:15]:
            VitalReading.objects.create(
                patient=patient,
                heart_rate=randint(65, 135),
                systolic_bp=randint(100, 170),
                diastolic_bp=randint(60, 100),
                oxygen_saturation=randint(85, 100),
                temperature=round(uniform(36.0, 39.5), 1),
                source='simulation',
            )
    return redirect('monitoring_dashboard')


@login_required
@permission_required('monitoring.view_vitalreading', raise_exception=True)
def patient_monitoring_history(request, patient_pk):
    patient = get_object_or_404(Patient, pk=patient_pk)
    readings = VitalReading.objects.filter(patient=patient).order_by('-recorded_at')
    page_obj = Paginator(readings, 15).get_page(request.GET.get('page') or 1)
    return render(
        request,
        'monitoring/patient_history.html',
        {
            'patient': patient,
            'readings': page_obj.object_list,
            'page_obj': page_obj,
            'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Monitoring', 'url': '/monitoring/'}, {'label': patient.mrn}],
        },
    )


def _readings_csv_response(readings):
    rows = ['Patient,Recorded At,Heart Rate,Blood Pressure,Oxygen Saturation,Temperature,Alert']
    for reading in readings:
        rows.append(f'{reading.patient},{reading.recorded_at},{reading.heart_rate},{reading.blood_pressure},{reading.oxygen_saturation},{reading.temperature},{reading.alert}')
    response = HttpResponse('\n'.join(rows), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="monitoring_readings.csv"'
    return response
