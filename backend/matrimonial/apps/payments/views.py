import razorpay
from django.conf import settings
from rest_framework import generics, views, permissions, status
from rest_framework.response import Response
from .models import SubscriptionPlan, PaymentLog, UserSubscription
from .serializers import PlanSerializer

from django.utils import timezone
from datetime import timedelta


# ---------------------------
# 1. List Plans
# ---------------------------
class SubscriptionPlanListView(generics.ListAPIView):
    """List all available subscription plans"""
    queryset = SubscriptionPlan.objects.all().order_by("price_inr")
    serializer_class = PlanSerializer
    permission_classes = [permissions.AllowAny]  # anyone can view plans


# ---------------------------
# 2. Create Order
# ---------------------------
class PaymentCreateOrderView(views.APIView):
    """Create a payment order (Razorpay)"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        plan_id = request.data.get("plan_id")
        if not plan_id:
            return Response({"error": "plan_id required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            plan = SubscriptionPlan.objects.get(id=plan_id)
        except SubscriptionPlan.DoesNotExist:
            return Response({"error": "Invalid plan"}, status=status.HTTP_404_NOT_FOUND)

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        amount = plan.price_inr * 100  # paise

        order = client.order.create({
            "amount": amount,
            "currency": "INR",
            "payment_capture": 1,
            "notes": {"plan_name": plan.name, "user": request.user.username},
        })

        PaymentLog.objects.create(
            user=request.user,
            provider="razorpay",
            amount=plan.price_inr,
            status="PENDING",
            payload=order,
            transaction_id=order["id"],
        )

        return Response({
            "order_id": order["id"],
            "amount": order["amount"],
            "currency": order["currency"],
            "plan": plan.name,
            "razorpay_key": settings.RAZORPAY_KEY_ID,
        }, status=status.HTTP_201_CREATED)


# ---------------------------
# 3. Verify Payment
# ---------------------------
class PaymentVerifyView(views.APIView):
    """Verify Razorpay payment and activate subscription"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # frontend must send these
        order_id = request.data.get("razorpay_order_id")
        payment_id = request.data.get("razorpay_payment_id")
        signature = request.data.get("razorpay_signature")
        plan_id = request.data.get("plan_id")

        if not all([order_id, payment_id, signature, plan_id]):
            return Response({"error": "Missing fields"}, status=status.HTTP_400_BAD_REQUEST)

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        try:
            # Verify signature
            client.utility.verify_payment_signature({
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature,
            })
        except razorpay.errors.SignatureVerificationError:
            # Mark payment as failed
            PaymentLog.objects.filter(transaction_id=order_id).update(status="FAILED")
            return Response({"error": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST)

        # Mark PaymentLog as success
        payment_log = PaymentLog.objects.filter(transaction_id=order_id).first()
        if payment_log:
            payment_log.status = "SUCCESS"
            payment_log.payload.update({
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature,
            })
            payment_log.save()

        # Activate subscription
        try:
            plan = SubscriptionPlan.objects.get(id=plan_id)
            start_at = timezone.now()
            end_at = start_at + timedelta(days=plan.duration_days)

            UserSubscription.objects.update_or_create(
                user=request.user,
                defaults={
                    "plan": plan,
                    "start_at": start_at,
                    "end_at": end_at,
                    "is_active": True,
                }
            )
        except SubscriptionPlan.DoesNotExist:
            return Response({"error": "Plan not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response({"detail": "Payment verified, subscription activated"}, status=status.HTTP_200_OK)



# ---------------------------
# 4. Webhook
# ---------------------------
class PaymentWebhookView(views.APIView):
    """Handle Razorpay/Stripe webhooks"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        PaymentLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            provider="razorpay",
            amount=0,
            status="WEBHOOK",
            payload=request.data,
        )
        return Response({"detail": "webhook received"}, status=status.HTTP_200_OK)
