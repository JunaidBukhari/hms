from django.urls import path

from .views import (
    auto_generate_schedule,
    leave_create,
    requirement_create,
    shift_create,
    shift_list,
    staff_create,
    staff_list,
)

urlpatterns = [
    path('staff/', staff_list, name='staff_list'),
    path('staff/add/', staff_create, name='staff_create'),
    path('shifts/', shift_list, name='shift_list'),
    path('shifts/add/', shift_create, name='shift_create'),
    path('shifts/auto-generate/', auto_generate_schedule, name='auto_generate_schedule'),
    path('requirements/add/', requirement_create, name='requirement_create'),
    path('leaves/add/', leave_create, name='leave_create'),
]
