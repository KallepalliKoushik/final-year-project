from django.urls import path
from . import views

app_name = "billing"

urlpatterns = [
    
    path("<str:tracking_number>/", views.generate_invoice, name="generate"),
    path(
    "invoice/<str:tracking_number>/pdf/",
    views.download_invoice_pdf,
    name="invoice_pdf"
),

]
