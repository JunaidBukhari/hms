from django.contrib import admin

from .models import ShiftAssignment, StaffLeave, StaffMember, StaffingRequirement

admin.site.register(StaffMember)
admin.site.register(ShiftAssignment)
admin.site.register(StaffingRequirement)
admin.site.register(StaffLeave)
