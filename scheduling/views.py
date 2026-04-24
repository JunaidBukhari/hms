from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponse
from django.shortcuts import redirect, render

from core.permissions import group_required
from core.utils import paginate_queryset

from .forms import (
    AutoScheduleForm,
    ShiftAssignmentForm,
    StaffLeaveForm,
    StaffMemberForm,
    StaffingRequirementForm,
)
from .models import ShiftAssignment, StaffLeave, StaffMember, StaffingRequirement
from .services import build_schedule


@login_required
@permission_required('scheduling.view_staffmember', raise_exception=True)
def staff_list(request):
    role = request.GET.get('role', '').strip()
    department = request.GET.get('department', '').strip()
    staff = StaffMember.objects.all().order_by('role', 'department', 'first_name')
    if role:
        staff = staff.filter(role=role)
    if department:
        staff = staff.filter(department__icontains=department)
    if request.GET.get('export') == 'csv':
        return _staff_csv_response(staff)
    page_obj = paginate_queryset(request, staff, per_page=10)
    return render(
        request,
        'scheduling/staff_list.html',
        {
            'staff': page_obj.object_list,
            'page_obj': page_obj,
            'role': role,
            'department': department,
            'role_choices': StaffMember.ROLE_CHOICES,
            'staff_form': StaffMemberForm(),
            'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Staff'}],
        },
    )


@login_required
@permission_required('scheduling.add_staffmember', raise_exception=True)
def staff_create(request):
    form = StaffMemberForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('staff_list')
    return render(
        request,
        'scheduling/staff_form.html',
        {'form': form, 'title': 'Add Staff Member', 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Staff', 'url': '/scheduling/staff/'}, {'label': 'Add Staff Member'}]},
    )


@login_required
@group_required('Admin', 'Nurse')
def shift_list(request):
    department = request.GET.get('department', '').strip()
    shift_type = request.GET.get('shift_type', '').strip()
    shifts = ShiftAssignment.objects.select_related('staff_member').order_by('-shift_date', 'shift_type')
    if department:
        shifts = shifts.filter(department__icontains=department)
    if shift_type:
        shifts = shifts.filter(shift_type=shift_type)
    if request.GET.get('export') == 'csv':
        return _shifts_csv_response(shifts)
    page_obj = paginate_queryset(request, shifts, per_page=10)
    requirements = StaffingRequirement.objects.order_by('department', 'shift_type', 'required_role')
    leaves = StaffLeave.objects.select_related('staff_member').order_by('-start_date')[:20]
    return render(
        request,
        'scheduling/shift_list.html',
        {
            'shifts': page_obj.object_list,
            'page_obj': page_obj,
            'requirements': requirements,
            'leaves': leaves,
            'department': department,
            'shift_type': shift_type,
            'shift_choices': ShiftAssignment.SHIFT_CHOICES,
            'shift_form': ShiftAssignmentForm(),
            'requirement_form': StaffingRequirementForm(),
            'leave_form': StaffLeaveForm(),
            'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Scheduling'}],
        },
    )


@login_required
@permission_required('scheduling.add_shiftassignment', raise_exception=True)
def shift_create(request):
    form = ShiftAssignmentForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('shift_list')
    return render(
        request,
        'scheduling/shift_form.html',
        {'form': form, 'title': 'Manual Shift Assignment', 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Scheduling', 'url': '/scheduling/shifts/'}, {'label': 'Manual Shift Assignment'}]},
    )


@login_required
@permission_required('scheduling.add_staffingrequirement', raise_exception=True)
def requirement_create(request):
    form = StaffingRequirementForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('shift_list')
    return render(
        request,
        'scheduling/requirement_form.html',
        {'form': form, 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Scheduling', 'url': '/scheduling/shifts/'}, {'label': 'Add Requirement'}]},
    )


@login_required
@permission_required('scheduling.add_staffleave', raise_exception=True)
def leave_create(request):
    form = StaffLeaveForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('shift_list')
    return render(
        request,
        'scheduling/leave_form.html',
        {'form': form, 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Scheduling', 'url': '/scheduling/shifts/'}, {'label': 'Record Leave'}]},
    )


@login_required
@permission_required('scheduling.add_shiftassignment', raise_exception=True)
def auto_generate_schedule(request):
    form = AutoScheduleForm(request.POST or None)
    if form.is_valid():
        created = build_schedule(form.cleaned_data['start_date'], form.cleaned_data['days'])
        messages.success(request, f'Generated {created} shift assignments.')
        return redirect('shift_list')
    return render(
        request,
        'scheduling/auto_schedule.html',
        {'form': form, 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Scheduling', 'url': '/scheduling/shifts/'}, {'label': 'Auto Generate'}]},
    )


def _staff_csv_response(staff):
    rows = ['Name,Role,Department,Availability,Max Shifts']
    for member in staff:
        rows.append(f'{member.first_name} {member.last_name},{member.role},{member.department},{member.availability},{member.max_shifts_per_week}')
    response = HttpResponse('\n'.join(rows), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="staff.csv"'
    return response


def _shifts_csv_response(shifts):
    rows = ['Staff,Date,Shift,Department']
    for shift in shifts:
        rows.append(f'{shift.staff_member},{shift.shift_date},{shift.shift_type},{shift.department}')
    response = HttpResponse('\n'.join(rows), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="shifts.csv"'
    return response
