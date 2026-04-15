from django.contrib.auth import get_user_model
from shipments.models import DeliveryAssignment

User = get_user_model()

def get_free_delivery_boy():
    delivery_boys = User.objects.filter(
        role="DELIVERY_BOY",
        is_active=True
    )

    for boy in delivery_boys:
        busy = DeliveryAssignment.objects.filter(
            delivery_boy=boy,
            completed=False
        ).exists()

        if not busy:
            return boy

    return None
