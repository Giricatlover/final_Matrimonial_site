from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.payments.models import SubscriptionPlan, UserSubscription, PaymentLog

User = get_user_model()


class SubscriptionActivationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass123")
        self.plan = SubscriptionPlan.objects.create(
            name="Basic Plan", price_inr=1000, duration_days=30
        )

    # ---------------------------
    # 1. Payment success creates subscription
    # ---------------------------
    def test_successful_payment_creates_subscription(self):
        PaymentLog.objects.create(
            user=self.user,
            provider="razorpay",
            amount=1000,
            status="SUCCESS",
            payload={"plan_id": self.plan.id},
        )

        sub = UserSubscription.objects.get(user=self.user)
        self.assertEqual(sub.plan, self.plan)
        self.assertTrue(sub.is_active)
        self.assertEqual((sub.end_at - sub.start_at).days, self.plan.duration_days)

    # ---------------------------
    # 2. Failed payment does nothing
    # ---------------------------
    def test_failed_payment_does_not_create_subscription(self):
        PaymentLog.objects.create(
            user=self.user,
            provider="razorpay",
            amount=1000,
            status="FAILED",
            payload={"plan_id": self.plan.id},
        )

        self.assertFalse(UserSubscription.objects.filter(user=self.user).exists())

    # ---------------------------
    # 3. Existing subscription is updated (renewal/upgrade)
    # ---------------------------
    def test_successful_payment_updates_existing_subscription(self):
        old_sub = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_at=timezone.now(),
            end_at=timezone.now() + timezone.timedelta(days=10),
            is_active=True,
        )

        PaymentLog.objects.create(
            user=self.user,
            provider="razorpay",
            amount=1000,
            status="SUCCESS",
            payload={"plan_id": self.plan.id},
        )

        new_sub = UserSubscription.objects.get(user=self.user)
        self.assertEqual(new_sub.plan, self.plan)
        self.assertTrue(new_sub.is_active)
        self.assertNotEqual(old_sub.end_at, new_sub.end_at)  # updated
