from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

from apps.payments.models import SubscriptionPlan, UserSubscription

User = get_user_model()


class UserSubscriptionTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="pass123")
        self.plan = SubscriptionPlan.objects.create(
            name="Basic Plan", price_inr=1000, duration_days=30
        )
        self.start_date = timezone.now()

    # ---------------------------
    # 1. Auto end_at calculation
    # ---------------------------
    def test_end_at_is_auto_calculated(self):
        sub = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_at=self.start_date,
            is_active=True,
        )
        self.assertIsNotNone(sub.end_at)
        self.assertEqual(
            (sub.end_at - sub.start_at).days, self.plan.duration_days
        )

    # ---------------------------
    # 2. Auto active/expired logic
    # ---------------------------
    def test_subscription_auto_deactivates_when_expired(self):
        expired_start = self.start_date - timedelta(days=40)
        sub = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_at=expired_start,
            # no end_at given → auto-set
            is_active=True,
        )
        sub.refresh_from_db()
        self.assertFalse(sub.is_active)

    def test_subscription_remains_active_if_valid(self):
        sub = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_at=self.start_date,
            is_active=True,
        )
        sub.refresh_from_db()
        self.assertTrue(sub.is_active)

    # ---------------------------
    # 3. Plan protection
    # ---------------------------
    def test_plan_protect_on_delete(self):
        sub = UserSubscription.objects.create(
            user=self.user,
            plan=self.plan,
            start_at=self.start_date,
            is_active=True,
        )
        with self.assertRaises(Exception):
            self.plan.delete()
