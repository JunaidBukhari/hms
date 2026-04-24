from django.urls import path

from .views import (
    claim_create,
    claim_update,
    claims_dashboard,
    invoice_create,
    invoice_detail,
    invoice_list,
    invoice_pdf,
)

urlpatterns = [
    path('invoices/', invoice_list, name='invoice_list'),
    path('invoices/add/', invoice_create, name='invoice_create'),
    path('invoices/<int:pk>/', invoice_detail, name='invoice_detail'),
    path('invoices/<int:pk>/pdf/', invoice_pdf, name='invoice_pdf'),
    path('claims/', claims_dashboard, name='claims_dashboard'),
    path('claims/invoice/<int:invoice_pk>/new/', claim_create, name='claim_create'),
    path('claims/<int:pk>/edit/', claim_update, name='claim_update'),
]
