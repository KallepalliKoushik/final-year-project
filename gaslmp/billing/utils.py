from decimal import Decimal


def calculate_invoice(weight_kg, declared_value):
    RATE_PER_KG = 50      # courier rate
    GST_PERCENT = 18      # GST %

    # Base courier charge
    base_amount = max(weight_kg * RATE_PER_KG, 50)  # minimum charge ₹50

    # GST only on base amount
    gst_amount = base_amount * GST_PERCENT / 100

    total_amount = base_amount + gst_amount

    return round(base_amount, 2), round(gst_amount, 2), round(total_amount, 2)
