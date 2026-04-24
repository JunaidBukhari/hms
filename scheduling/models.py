from django.db import models

class StaffMember(models.Model):
    ROLE_CHOICES = [('Doctor', 'Doctor'), ('Nurse', 'Nurse'), ('Admin', 'Admin'), ('Billing', 'Billing')]
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    department = models.CharField(max_length=100, blank=True)
    qualification = models.CharField(max_length=100, blank=True)
    availability = models.CharField(max_length=255, help_text='Comma separated availability e.g. Morning,Evening', blank=True)
    max_shifts_per_week = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"

class ShiftAssignment(models.Model):
    SHIFT_CHOICES = [('Morning', 'Morning'), ('Evening', 'Evening'), ('Night', 'Night')]
    staff_member = models.ForeignKey(StaffMember, on_delete=models.CASCADE)
    shift_date = models.DateField()
    shift_type = models.CharField(max_length=20, choices=SHIFT_CHOICES)
    department = models.CharField(max_length=100, blank=True)

    class Meta:
        unique_together = ('staff_member', 'shift_date', 'shift_type')

    def __str__(self):
        return f"{self.staff_member} - {self.shift_date} - {self.shift_type}"


class StaffingRequirement(models.Model):
    SHIFT_CHOICES = ShiftAssignment.SHIFT_CHOICES
    ROLE_CHOICES = StaffMember.ROLE_CHOICES

    department = models.CharField(max_length=100)
    shift_type = models.CharField(max_length=20, choices=SHIFT_CHOICES)
    required_role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    minimum_staff = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('department', 'shift_type', 'required_role')

    def __str__(self):
        return f"{self.department} {self.shift_type} {self.required_role}"


class StaffLeave(models.Model):
    staff_member = models.ForeignKey(StaffMember, on_delete=models.CASCADE, related_name='leaves')
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ('start_date', 'end_date')

    def __str__(self):
        return f"{self.staff_member} leave {self.start_date} to {self.end_date}"
