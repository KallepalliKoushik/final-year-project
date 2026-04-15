from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from shipments.models import Shipment, DeliveryAssignment
from reports.models import AuditLog


@login_required
def delivery_dashboard(request):
    if not request.user.is_delivery_boy():
        return redirect("shipments:dashboard")

    assignments = DeliveryAssignment.objects.filter(
        delivery_boy=request.user,
        completed=False
    ).select_related("shipment")

    return render(request, "delivery/dashboard.html", {
        "assignments": assignments
    })
@login_required
def update_delivery_status(request, tracking_number):
    assignment = get_object_or_404(
        DeliveryAssignment,
        shipment__tracking_number=tracking_number,
        delivery_boy=request.user,
        completed=False
    )

    shipment = assignment.shipment

    if request.method == "POST":
        new_status = request.POST.get("status")

        allowed = {
            "IN_TRANSIT": "OUT_FOR_DELIVERY",
            "OUT_FOR_DELIVERY": "DELIVERED",
        }

        if shipment.status in allowed and new_status == allowed[shipment.status]:
            shipment.status = new_status
            shipment.save()

            AuditLog.objects.create(
                user=request.user,
                shipment=shipment,
                action="STATUS_UPDATE",
                details=f"Delivery boy updated status to {new_status}"
            )

            from accounts.models import Notification
            if shipment.courier:
                Notification.objects.create(
                    user=shipment.courier,
                    message=f"Update: Shipment {shipment.tracking_number} is now {new_status} by Delivery Boy {request.user.username}.",
                    link="/shipments/dashboard/"
                )

            if new_status == "DELIVERED":
                assignment.completed = True
                assignment.save()
                
                # Add commission to vault
                from decimal import Decimal
                commission_amount = Decimal('50.00')
                request.user.vault_balance += commission_amount
                request.user.save(update_fields=['vault_balance'])

                messages.success(request, f"Shipment delivered successfully 🎉 ₹{commission_amount} added to your vault!")
                return redirect("delivery:dashboard")

        messages.error(request, "Invalid status update.")

    return render(request, "delivery/update_status.html", {
        "shipment": shipment
    })
