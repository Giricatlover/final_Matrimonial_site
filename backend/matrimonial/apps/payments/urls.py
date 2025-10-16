from django.urls import path
from .views import (
    SubscriptionPlanListView,
    PaymentCreateOrderView,
    PaymentVerifyView,
    PaymentWebhookView,
)

app_name = "payments"

urlpatterns = [
    path("plans/", SubscriptionPlanListView.as_view(), name="plans-list"),
    path("create-order/", PaymentCreateOrderView.as_view(), name="create-order"),
    path("verify/", PaymentVerifyView.as_view(), name="verify-payment"),
    path("webhook/", PaymentWebhookView.as_view(), name="payment-webhook"),
]
