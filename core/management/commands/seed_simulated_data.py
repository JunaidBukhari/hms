from datetime import date, timedelta
from random import choice, randint, uniform
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission, User
from patients.models import Patient
from scheduling.models import ShiftAssignment, StaffMember, StaffingRequirement
from billing.models import InsuranceClaim, Invoice
from monitoring.models import VitalReading

class Command(BaseCommand):
    help = "Seed the database with simulated hospital data."

    def handle(self, *args, **options):
        groups = {name: Group.objects.get_or_create(name=name)[0] for name in ['Admin', 'Doctor', 'Nurse', 'Billing']}
        self._assign_group_permissions(groups)
        self._ensure_user('admin', 'Admin', 'admin12345', is_superuser=True)
        self._ensure_user('doctor_demo', 'Doctor', 'doctor12345')
        self._ensure_user('nurse_demo', 'Nurse', 'nurse12345')
        self._ensure_user('billing_demo', 'Billing', 'billing12345')

        if Patient.objects.count() == 0:
            diagnoses = ['Hypertension', 'Diabetes', 'Asthma', 'Fever', 'COVID-like symptoms', 'Routine Checkup']
            departments = ['Emergency', 'Cardiology', 'Ward', 'Pulmonology']
            for i in range(30):
                Patient.objects.create(
                    mrn=f'MRN-{i + 1:05d}',
                    first_name=f'Patient{i+1}',
                    last_name='Demo',
                    age=randint(18, 80),
                    gender=choice(['Male', 'Female']),
                    phone=f'0300{randint(1000000,9999999)}',
                    emergency_contact_name=f'Contact {i+1}',
                    emergency_contact_phone=f'0311{randint(1000000,9999999)}',
                    admission_status=choice(['Outpatient', 'Admitted', 'Discharged']),
                    admission_date=date.today() - timedelta(days=randint(0, 10)),
                    department=choice(departments),
                    ward=choice(['A', 'B', 'ICU']),
                    bed=f'B-{randint(1, 20)}',
                    diagnosis=choice(diagnoses),
                    medical_history='Simulated medical history for dissertation prototype.',
                    treatment_history='Simulated treatment history entry.',
                    prescription='Paracetamol / lifestyle advice / follow-up plan.',
                    insurance_provider=choice(['Alpha Insurance', 'MedSecure', 'CarePlus']),
                    insurance_number=f'INS-{randint(10000,99999)}'
                )

        if StaffMember.objects.count() == 0:
            roles = [
                ('Doctor', 'MBBS, FCPS', 'Emergency'),
                ('Doctor', 'MBBS', 'Cardiology'),
                ('Nurse', 'RN', 'Ward'),
                ('Nurse', 'BSN', 'Emergency'),
                ('Admin', 'Office Admin', 'Front Desk'),
                ('Billing', 'Accounts Officer', 'Finance'),
            ]
            for i in range(12):
                role, qual, department = choice(roles)
                StaffMember.objects.create(
                    first_name=f'Staff{i+1}',
                    last_name='Member',
                    role=role,
                    department=department,
                    qualification=qual,
                    availability=choice(['Morning,Evening', 'Morning,Night', 'Evening,Night', 'Morning,Evening,Night']),
                    max_shifts_per_week=choice([4, 5, 6]),
                )

        doctors = list(StaffMember.objects.filter(role='Doctor'))
        for index, patient in enumerate(Patient.objects.filter(assigned_doctor__isnull=True)):
            if doctors:
                patient.assigned_doctor = doctors[index % len(doctors)]
                patient.save(update_fields=['assigned_doctor'])

        if StaffingRequirement.objects.count() == 0:
            requirements = [
                ('Emergency', 'Morning', 'Doctor', 1),
                ('Emergency', 'Morning', 'Nurse', 2),
                ('Emergency', 'Evening', 'Doctor', 1),
                ('Ward', 'Morning', 'Nurse', 2),
                ('Ward', 'Night', 'Nurse', 1),
                ('Finance', 'Morning', 'Billing', 1),
            ]
            for department, shift_type, role, minimum_staff in requirements:
                StaffingRequirement.objects.create(
                    department=department,
                    shift_type=shift_type,
                    required_role=role,
                    minimum_staff=minimum_staff,
                )

        if Invoice.objects.count() == 0:
            patients = list(Patient.objects.all())
            for p in patients[:20]:
                Invoice.objects.create(
                    patient=p,
                    consultation_fee=Decimal(randint(1000, 3000)),
                    diagnostics_fee=Decimal(randint(500, 4000)),
                    treatment_fee=Decimal(randint(1000, 8000)),
                    medication_fee=Decimal(randint(300, 2500)),
                    status=choice(['Issued', 'Paid', 'Draft']),
                )

        if InsuranceClaim.objects.count() == 0:
            for invoice in Invoice.objects.select_related('patient')[:12]:
                InsuranceClaim.objects.create(
                    invoice=invoice,
                    provider=invoice.patient.insurance_provider or 'CarePlus',
                    status=choice(['Draft', 'Submitted', 'Approved', 'Rejected']),
                    submission_date=date.today() - timedelta(days=randint(0, 5)),
                    rejection_reason='Missing supporting documentation.' if randint(0, 4) == 0 else '',
                    notes='Simulated claim workflow entry.',
                )

        if VitalReading.objects.count() == 0:
            for p in Patient.objects.all()[:15]:
                VitalReading.objects.create(
                    patient=p,
                    heart_rate=randint(65, 135),
                    systolic_bp=randint(100, 170),
                    diastolic_bp=randint(60, 100),
                    oxygen_saturation=randint(85, 100),
                    temperature=round(uniform(36.0, 39.5), 1),
                    source='seed',
                )

        if ShiftAssignment.objects.count() == 0:
            start = date.today()
            for requirement in StaffingRequirement.objects.all():
                candidates = StaffMember.objects.filter(role=requirement.required_role)
                for day_offset in range(3):
                    shift_date = start + timedelta(days=day_offset)
                    for member in candidates[: requirement.minimum_staff]:
                        ShiftAssignment.objects.get_or_create(
                            staff_member=member,
                            shift_date=shift_date,
                            shift_type=requirement.shift_type,
                            defaults={'department': requirement.department},
                        )

        self.stdout.write(self.style.SUCCESS('Simulated data seeded successfully.'))

    def _assign_group_permissions(self, groups):
        admin_perms = Permission.objects.filter(content_type__app_label__in=['patients', 'scheduling', 'billing', 'monitoring'])
        groups['Admin'].permissions.set(admin_perms)

        doctor_perms = Permission.objects.filter(codename__in=[
            'view_patient', 'add_patient', 'change_patient',
            'view_vitalreading', 'add_vitalreading', 'change_vitalreading',
        ])
        groups['Doctor'].permissions.set(doctor_perms)

        nurse_perms = Permission.objects.filter(codename__in=[
            'view_patient', 'view_vitalreading', 'add_vitalreading', 'view_shiftassignment',
        ])
        groups['Nurse'].permissions.set(nurse_perms)

        billing_perms = Permission.objects.filter(codename__in=[
            'view_invoice', 'add_invoice', 'change_invoice',
            'view_insuranceclaim', 'add_insuranceclaim', 'change_insuranceclaim',
        ])
        groups['Billing'].permissions.set(billing_perms)

    def _ensure_user(self, username, group_name, password, is_superuser=False):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={'email': f'{username}@example.com', 'is_staff': True},
        )
        user.set_password(password)
        user.is_staff = True
        user.is_superuser = is_superuser
        user.save()
        if not is_superuser:
            user.groups.set([Group.objects.get(name=group_name)])
