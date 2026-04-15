import numpy as np
from decimal import Decimal

def calculate_risk_score(weight_kg, declared_value, source_city, dest_city):
    """
    Rule-based fraud detection (ML-inspired).
    Returns: (risk_score, risk_details)
    """

    risk_level = "LOW"
    reasons = []

    weight = max(float(weight_kg), 0.1)
    value = float(declared_value)

    # Rule 1: High value per kg → smuggling risk
    value_per_kg = value / weight
    if value_per_kg > 5000:
        risk_level = "HIGH"
        reasons.append(f"High value/weight ratio (₹{value_per_kg:.0f}/kg)")

    # Rule 2: Same city + high value → laundering risk
    if source_city.lower() == dest_city.lower() and value > 10000:
        if risk_level == "LOW":
            risk_level = "MEDIUM"
        reasons.append("High-value shipment within same city")

    # Rule 3: Very low weight + high value
    if weight_kg < 0.1 and value > 2000:
        risk_level = "HIGH"
        reasons.append("Suspiciously light, high-value package")

    return risk_level, "; ".join(reasons)
