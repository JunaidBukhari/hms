from datetime import date

from django.contrib.auth.models import Group, User
from django.contrib.messages.storage.fallback import FallbackStorage
from django.test import RequestFactory
from django.test import TestCase
from django.urls import reverse

from .models import ShiftAssignment, StaffLeave, StaffMember, StaffingRequirement
from .services import build_schedule
from .views import shift_list


class SchedulingTests(TestCase):
    def setUp(self):
        nurse_group = Group.objects.create(name='Nurse')
        self.user = User.objects.create_user(username='nurse_view', password='pass12345')
        self.user.groups.add(nurse_group)
        self.client.login(username='nurse_view', password='pass12345')
        self.factory = RequestFactory()

    def test_build_schedule_respects_leave(self):
        staff = StaffMember.objects.create(
            first_name='Nurse',
            last_name='One',
            role='Nurse',
            department='Ward',
            availability='Morning',
            max_shifts_per_week=5,
        )
        StaffMember.objects.create(
            first_name='Nurse',
            last_name='Two',
            role='Nurse',
            department='Ward',
            availability='Morning',
            max_shifts_per_week=5,
        )
        StaffLeave.objects.create(staff_member=staff, start_date=date.today(), end_date=date.today())
        StaffingRequirement.objects.create(department='Ward', shift_type='Morning', required_role='Nurse', minimum_staff=1)
        build_schedule(date.today(), 1)
        assignment = ShiftAssignment.objects.get()
        self.assertNotEqual(assignment.staff_member, staff)

    def test_nurse_can_view_shift_list(self):
        request = self.factory.get(reverse('shift_list'))
        request.user = self.user
        setattr(request, 'session', self.client.session)
        setattr(request, '_messages', FallbackStorage(request))
        response = shift_list(request)
        self.assertEqual(response.status_code, 200)
