from collections import defaultdict
from datetime import timedelta

from .models import ShiftAssignment, StaffLeave, StaffMember, StaffingRequirement


def build_schedule(start_date, days):
    created = 0
    assignment_counts = defaultdict(int)

    for requirement in StaffingRequirement.objects.order_by('department', 'shift_type', 'required_role'):
        for day_offset in range(days):
            shift_date = start_date + timedelta(days=day_offset)
            required_count = requirement.minimum_staff
            existing_count = ShiftAssignment.objects.filter(
                shift_date=shift_date,
                shift_type=requirement.shift_type,
                department=requirement.department,
                staff_member__role=requirement.required_role,
            ).count()
            remaining = max(required_count - existing_count, 0)
            if not remaining:
                continue

            candidates = StaffMember.objects.filter(
                role=requirement.required_role,
                is_active=True,
            ).order_by('first_name', 'last_name')
            if requirement.department:
                dept_candidates = candidates.filter(department=requirement.department)
                if dept_candidates.exists():
                    candidates = dept_candidates

            candidates = [
                member for member in candidates
                if _is_available(member, requirement.shift_type, shift_date)
            ]
            candidates.sort(key=lambda member: (assignment_counts[member.id], member.first_name, member.last_name))

            for member in candidates:
                if remaining <= 0:
                    break
                assignment, was_created = ShiftAssignment.objects.get_or_create(
                    staff_member=member,
                    shift_date=shift_date,
                    shift_type=requirement.shift_type,
                    defaults={'department': requirement.department},
                )
                if was_created:
                    assignment_counts[member.id] += 1
                    created += 1
                    remaining -= 1

    return created


def _is_available(member, shift_type, shift_date):
    allowed_shifts = [value.strip() for value in member.availability.split(',') if value.strip()]
    if allowed_shifts and shift_type not in allowed_shifts:
        return False
    if ShiftAssignment.objects.filter(staff_member=member, shift_date=shift_date).exists():
        return False
    if StaffLeave.objects.filter(
        staff_member=member,
        start_date__lte=shift_date,
        end_date__gte=shift_date,
    ).exists():
        return False
    current_week_count = ShiftAssignment.objects.filter(
        staff_member=member,
        shift_date__gte=shift_date - timedelta(days=6),
        shift_date__lte=shift_date,
    ).count()
    if current_week_count >= member.max_shifts_per_week:
        return False
    return True
