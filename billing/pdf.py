from django.http import HttpResponse

try:
    from xhtml2pdf import pisa
except Exception:  # pragma: no cover - optional dependency fallback
    pisa = None


def invoice_pdf_response(invoice):
    if pisa is not None:
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Helvetica, Arial, sans-serif; padding: 24px; }}
                h1 {{ color: #0d6efd; font-size: 22px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
                td, th {{ border: 1px solid #d9d9d9; padding: 8px; text-align: left; }}
            </style>
        </head>
        <body>
            <h1>Hospital Management System Invoice</h1>
            <p><strong>Invoice Number:</strong> {invoice.invoice_number}</p>
            <p><strong>Patient:</strong> {invoice.patient}</p>
            <p><strong>Status:</strong> {invoice.status}</p>
            <table>
                <tr><th>Item</th><th>Amount</th></tr>
                <tr><td>Consultation Fee</td><td>{invoice.consultation_fee}</td></tr>
                <tr><td>Diagnostics Fee</td><td>{invoice.diagnostics_fee}</td></tr>
                <tr><td>Treatment Fee</td><td>{invoice.treatment_fee}</td></tr>
                <tr><td>Medication Fee</td><td>{invoice.medication_fee}</td></tr>
                <tr><td><strong>Total</strong></td><td><strong>{invoice.total_amount}</strong></td></tr>
            </table>
            <p><strong>Notes:</strong> {invoice.notes or '-'}</p>
        </body>
        </html>
        """
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{invoice.invoice_number}.pdf"'
        pisa.CreatePDF(html, dest=response)
        return response

    lines = [
        "Hospital Management System Invoice",
        f"Invoice Number: {invoice.invoice_number}",
        f"Patient: {invoice.patient}",
        f"Status: {invoice.status}",
        f"Consultation Fee: {invoice.consultation_fee}",
        f"Diagnostics Fee: {invoice.diagnostics_fee}",
        f"Treatment Fee: {invoice.treatment_fee}",
        f"Medication Fee: {invoice.medication_fee}",
        f"Total: {invoice.total_amount}",
    ]
    if invoice.notes:
        lines.append(f"Notes: {invoice.notes}")

    escaped_lines = [
        line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        for line in lines
    ]
    text_commands = []
    y_position = 780
    for line in escaped_lines:
        text_commands.append(f"BT /F1 12 Tf 50 {y_position} Td ({line}) Tj ET")
        y_position -= 18
    stream = "\n".join(text_commands)

    objects = [
        "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
        "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj",
        "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj",
        "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj",
        f"5 0 obj << /Length {len(stream.encode('latin-1', errors='ignore'))} >> stream\n{stream}\nendstream endobj",
    ]
    pdf_parts = ["%PDF-1.4\n"]
    offsets = [0]
    for obj in objects:
        offsets.append(sum(len(part.encode('latin-1', errors='ignore')) for part in pdf_parts))
        pdf_parts.append(obj + "\n")
    xref_start = sum(len(part.encode('latin-1', errors='ignore')) for part in pdf_parts)
    pdf_parts.append("xref\n0 6\n")
    pdf_parts.append("0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf_parts.append(f"{offset:010d} 00000 n \n")
    pdf_parts.append("trailer << /Root 1 0 R /Size 6 >>\n")
    pdf_parts.append(f"startxref\n{xref_start}\n%%EOF")
    pdf = "".join(pdf_parts)
    response = HttpResponse(pdf.encode('latin-1', errors='ignore'), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{invoice.invoice_number}.pdf"'
    return response
