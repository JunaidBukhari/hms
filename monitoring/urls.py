from django.urls import path

from .views import (
    add_reading,
    monitoring_dashboard,
    monitoring_feed,
    patient_monitoring_history,
    simulate_readings,
)

urlpatterns = [
    path('', monitoring_dashboard, name='monitoring_dashboard'),
    path('feed/', monitoring_feed, name='monitoring_feed'),
    path('add/', add_reading, name='add_reading'),
    path('simulate/', simulate_readings, name='simulate_readings'),
    path('patients/<int:patient_pk>/', patient_monitoring_history, name='patient_monitoring_history'),
]
