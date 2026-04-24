from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from core.utils import paginate_queryset

from .forms import InsuranceClaimForm, InvoiceForm
from .models import InsuranceClaim, Invoice
from .pdf import invoice_pdf_response


@login_required
@permission_required('billing.view_invoice', raise_exception=True)
def invoice_list(request):
    patient_id = request.GET.get('patient')
    status = request.GET.get('status', '').strip()
    invoices = Invoice.objects.select_related('patient').order_by('-created_at')
    if patient_id:
        invoices = invoices.filter(patient_id=patient_id)
    if status:
        invoices = invoices.filter(status=status)
    if request.GET.get('export') == 'csv':
        return _invoice_csv_response(invoices)
    page_obj = paginate_queryset(request, invoices, per_page=10)
    return render(
        request,
        'billing/invoice_list.html',
        {
            'invoices': page_obj.object_list,
            'page_obj': page_obj,
            'patient_id': patient_id,
            'status': status,
            'status_choices': Invoice.STATUS_CHOICES,
            'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Billing'}],
        },
    )


@login_required
@permission_required('billing.add_invoice', raise_exception=True)
def invoice_create(request):
    form = InvoiceForm(request.POST or None)
    if form.is_valid():
        invoice = form.save()
        return redirect('invoice_detail', pk=invoice.pk)
    return render(
        request,
        'billing/invoice_form.html',
        {'form': form, 'title': 'Create Invoice', 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Billing', 'url': '/billing/invoices/'}, {'label': 'Create Invoice'}]},
    )


@login_required
@permission_required('billing.view_invoice', raise_exception=True)
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related('patient'), pk=pk)
    return render(
        request,
        'billing/invoice_detail.html',
        {'invoice': invoice, 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Billing', 'url': '/billing/invoices/'}, {'label': invoice.invoice_number}]},
    )


@login_required
@permission_required('billing.view_invoice', raise_exception=True)
def invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related('patient'), pk=pk)
    return invoice_pdf_response(invoice)


@login_required
@permission_required('billing.view_insuranceclaim', raise_exception=True)
def claims_dashboard(request):
    claims = InsuranceClaim.objects.select_related('invoice', 'invoice__patient').order_by('-created_at')
    status = request.GET.get('status', '').strip()
    if status:
        claims = claims.filter(status=status)
    if request.GET.get('export') == 'csv':
        return _claims_csv_response(claims)
    page_obj = paginate_queryset(request, claims, per_page=10)
    status_totals = claims.values('status').annotate(total=Count('id'))
    totals = {item['status']: item['total'] for item in status_totals}
    billed_total = Invoice.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    return render(
        request,
        'billing/claims_dashboard.html',
        {
            'claims': page_obj.object_list,
            'page_obj': page_obj,
            'approved': totals.get('Approved', 0),
            'pending': totals.get('Submitted', 0) + totals.get('Draft', 0),
            'rejected': totals.get('Rejected', 0),
            'billed_total': billed_total,
            'status': status,
            'status_choices': InsuranceClaim.STATUS_CHOICES,
            'chart_labels': ['Approved', 'Pending', 'Rejected'],
            'chart_values': [totals.get('Approved', 0), totals.get('Submitted', 0) + totals.get('Draft', 0), totals.get('Rejected', 0)],
            'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Claims'}],
        },
    )


@login_required
@permission_required('billing.add_insuranceclaim', raise_exception=True)
def claim_create(request, invoice_pk):
    invoice = get_object_or_404(Invoice.objects.select_related('patient'), pk=invoice_pk)
    instance = getattr(invoice, 'claim', None)
    form = InsuranceClaimForm(request.POST or None, instance=instance)
    if form.is_valid():
        claim = form.save(commit=False)
        claim.invoice = invoice
        claim.save()
        return redirect('claims_dashboard')
    return render(
        request,
        'billing/claim_form.html',
        {'form': form, 'invoice': invoice, 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Claims', 'url': '/billing/claims/'}, {'label': 'Create Claim'}]},
    )


@login_required
@permission_required('billing.change_insuranceclaim', raise_exception=True)
def claim_update(request, pk):
    claim = get_object_or_404(InsuranceClaim.objects.select_related('invoice', 'invoice__patient'), pk=pk)
    form = InsuranceClaimForm(request.POST or None, instance=claim)
    if form.is_valid():
        form.save()
        return redirect('claims_dashboard')
    return render(
        request,
        'billing/claim_form.html',
        {'form': form, 'invoice': claim.invoice, 'claim': claim, 'crumbs': [{'label': 'Dashboard', 'url': '/'}, {'label': 'Claims', 'url': '/billing/claims/'}, {'label': claim.claim_number}]},
    )


def _invoice_csv_response(invoices):
    rows = ['Invoice,Patient,Total,Status,Created']
    for invoice in invoices:
        rows.append(f'{invoice.invoice_number},{invoice.patient},{invoice.total_amount},{invoice.status},{invoice.created_at}')
    response = HttpResponse('\n'.join(rows), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="invoices.csv"'
    return response


def _claims_csv_response(claims):
    rows = ['Claim,Invoice,Patient,Provider,Status,Submission Date']
    for claim in claims:
        rows.append(f'{claim.claim_number},{claim.invoice.invoice_number},{claim.invoice.patient},{claim.provider},{claim.status},{claim.submission_date or ""}')
    response = HttpResponse('\n'.join(rows), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="claims.csv"'
    return response
