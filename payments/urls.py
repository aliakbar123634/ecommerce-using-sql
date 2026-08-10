from django.urls import path

from .views import (
    PaymentListCreateView,
    PaymentDetailView,
)


urlpatterns = [

    # GET all payments
    # POST new payment
    path(
        "payments/",
        PaymentListCreateView.as_view(),
        name="payment-list-create"
    ),

    # GET single payment
    path(
        "payments/<int:payment_id>/",
        PaymentDetailView.as_view(),
        name="payment-detail"
    ),
]