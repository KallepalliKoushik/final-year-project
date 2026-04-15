from django.db import models
from django.utils import timezone
from shipments.models import Shipment

class Invoice(models.Model):
    shipment = models.OneToOneField(Shipment, on_delete=models.CASCADE)
    base_amount = models.DecimalField(max_digits=10, decimal_places=2)
    gst_amount = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    generated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Invoice for {self.shipment.tracking_number}"
