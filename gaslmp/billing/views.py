from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from shipments.models import Shipment
from .models import Invoice
from .utils import calculate_invoice
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm




@login_required
def download_invoice_pdf(request, tracking_number):
    invoice = get_object_or_404(
        Invoice,
        shipment__tracking_number=tracking_number
    )

    shipment = invoice.shipment

    # 🚫 Safety check
    if shipment.status == "REJECTED":
        return HttpResponse("Invoice not available for rejected shipments", status=403)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=Invoice_{tracking_number}.pdf'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    y = height - 2 * cm

    p.setFont("Helvetica-Bold", 16)
    p.drawString(2 * cm, y, "GA-SLMP Shipment Invoice")
    y -= 1.5 * cm

    p.setFont("Helvetica", 11)
    p.drawString(2 * cm, y, f"Tracking Number: {shipment.tracking_number}")
    y -= 0.8 * cm
    p.drawString(2 * cm, y, f"Status: {shipment.get_status_display()}")
    y -= 0.8 * cm
    p.drawString(2 * cm, y, f"Sender: {shipment.sender_name}")
    y -= 0.8 * cm
    p.drawString(2 * cm, y, f"Receiver: {shipment.receiver_name}")
    y -= 0.8 * cm
    p.drawString(2 * cm, y, f"Weight: {shipment.weight_kg} kg")
    y -= 0.8 * cm
    p.drawString(2 * cm, y, f"Declared Value: ₹{shipment.declared_value}")
    y -= 1.2 * cm

    p.setFont("Helvetica-Bold", 12)
    p.drawString(2 * cm, y, "Billing Details")
    y -= 1 * cm

    p.setFont("Helvetica", 11)
    p.drawString(2 * cm, y, f"Base Amount: ₹{invoice.base_amount}")
    y -= 0.8 * cm
    p.drawString(2 * cm, y, f"GST Amount: ₹{invoice.gst_amount}")
    y -= 0.8 * cm
    p.drawString(2 * cm, y, f"Total Amount: ₹{invoice.total_amount}")
    y -= 1.2 * cm

    p.setFont("Helvetica-Oblique", 9)
    p.drawString(2 * cm, y, "This is a system-generated invoice.")

    p.showPage()
    p.save()

    return response

@login_required
def generate_invoice(request, tracking_number):
    shipment = get_object_or_404(Shipment, tracking_number=tracking_number)

    if shipment.status == "REJECTED":
        return render(request, "billing/invoice_detail.html", {
        "error": "Invoice cannot be generated for rejected shipments."
    })

    base, gst, total = calculate_invoice(
        shipment.weight_kg, shipment.declared_value
    )

    invoice, _ = Invoice.objects.get_or_create(
        shipment=shipment,
        defaults={
            "base_amount": base,
            "gst_amount": gst,
            "total_amount": total,
        },
    )

    return render(request, "billing/invoice_detail.html", {"invoice": invoice})


