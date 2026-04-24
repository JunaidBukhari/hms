from django import forms

from .models import ShiftAssignment, StaffLeave, StaffMember, StaffingRequirement


class StaffMemberForm(forms.ModelForm):
    class Meta:
        model = StaffMember
        fields = '__all__'


class ShiftAssignmentForm(forms.ModelForm):
    class Meta:
        model = ShiftAssignment
        fields = '__all__'
        widgets = {'shift_date': forms.DateInput(attrs={'type': 'date'})}


class StaffingRequirementForm(forms.ModelForm):
    class Meta:
        model = StaffingRequirement
        fields = '__all__'


class StaffLeaveForm(forms.ModelForm):
    class Meta:
        model = StaffLeave
        fields = '__all__'
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


class AutoScheduleForm(forms.Form):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    days = forms.IntegerField(min_value=1, max_value=31, initial=7)
