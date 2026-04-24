from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from billing.models import Invoice
from monitoring.models import VitalReading
from core.utils import paginate_queryset

from .forms import PatientForm
from .models import Patient


@login_required
@permission_required('patients.view_patient', raise_exception=True)
def patient_list(request):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    department = request.GET.get('department', '').strip()

    patients = Patient.objects.select_related('assigned_doctor').order_by('-created_at')
    if q:
        patients = patients.filter(
            Q(mrn__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(diagnosis__icontains=q)
            | Q(insurance_number__icontains=q)
        )
    if status:
        patients = patients.filter(admission_status=status)
    if department:
        patients = patients.filter(department__icontains=department)
    if request.GET.get('export') == 'csv':
        return _patients_csv_response(patients)
    page_obj = paginate_queryset(request, patients, per_page=10)

    return render(
        request,
        'patients/patient_list.html',
        {
            'patients': page_obj.object_list,
            'page_obj': page_obj,
            'q': q,
            'status': status,
            'department': department,
            'status_choices': Patient.ADMISSION_STATUS_CHOICES,
            'crumbs': [
                {'label': 'Dashboard', 'url': '/'},
                {'label': 'Patients'},
            ],
        },
    )


@login_required
@permission_required('patients.add_patient', raise_exception=True)
def patient_create(request):
    form = PatientForm(request.POST or None)
    if form.is_valid():
        patient = form.save()
        return redirect('patient_detail', pk=patient.pk)
    return render(
        request,
        'patients/patient_form.html',
        {'form': form, 'title': 'Add Patient', 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Patients', 'url': '/patients/'}, {'label': 'Add Patient'}]},
    )


@login_required
@permission_required('patients.change_patient', raise_exception=True)
def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    form = PatientForm(request.POST or None, instance=patient)
    if form.is_valid():
        form.save()
        return redirect('patient_detail', pk=patient.pk)
    return render(
        request,
        'patients/patient_form.html',
        {'form': form, 'title': 'Edit Patient', 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Patients', 'url': '/patients/'}, {'label': 'Edit Patient'}]},
    )


@login_required
@permission_required('patients.view_patient', raise_exception=True)
def patient_detail(request, pk):
    patient = get_object_or_404(Patient.objects.select_related('assigned_doctor'), pk=pk)
    invoices = Invoice.objects.filter(patient=patient).order_by('-created_at')[:5]
    readings = VitalReading.objects.filter(patient=patient).order_by('-recorded_at')[:10]
    return render(
        request,
        'patients/patient_detail.html',
        {
            'patient': patient,
            'invoices': invoices,
            'readings': readings,
            'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Patients', 'url': '/patients/'}, {'label': patient.mrn}],
        },
    )


def _patients_csv_response(patients):
    rows = ['MRN,First Name,Last Name,Status,Department,Diagnosis']
    for patient in patients:
        rows.append(
            f'{patient.mrn},{patient.first_name},{patient.last_name},{patient.admission_status},{patient.department},{patient.diagnosis}'
        )
    response = HttpResponse('\n'.join(rows), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="patients.csv"'
    return response
