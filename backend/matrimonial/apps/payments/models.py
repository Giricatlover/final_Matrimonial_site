from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator

from django.core.exceptions import ValidationError
import json

from django.utils import timezone

from django.utils import timezone
from datetime import timedelta

from django.db.models.signals import post_save
from django.dispatch import receiver

class SubscriptionPlan(models.Model):
    name = models.CharField(max_length=80)
    price_inr = models.PositiveIntegerField()
    duration_days = models.PositiveIntegerField()

    def __str__(self):
        return self.name


class UserSubscription(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscription"
    )
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Auto-set end_at if not provided
        if self.start_at and not self.end_at:
            self.end_at = self.start_at + timedelta(days=self.plan.duration_days)

        # Auto-deactivate if expired
        if self.end_at and self.end_at < timezone.now():
            self.is_active = False

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} → {self.plan} ({'Active' if self.is_active else 'Expired'})"


class PaymentLog(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("SUCCESS", "Success"),
        ("FAILED", "Failed"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    provider = models.CharField(max_length=20)  # razorpay / stripe
    transaction_id = models.CharField(max_length=100, unique=True, null=True, blank=True)  # ✅ Unique transaction ID
    amount = models.DecimalField(
        max_digits=12,  # ✅ slightly bigger to handle large values
        decimal_places=2,
        validators=[MinValueValidator(1)]
    )
    status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    payload = models.JSONField(default=dict, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        # ✅ Validate JSON payload if it’s a string
        if isinstance(self.payload, str):
            try:
                json.loads(self.payload)
            except Exception:
                raise ValidationError("Payload must be valid JSON")

    def __str__(self):
        return f"{self.user} - {self.transaction_id} - {self.status} - {self.amount}"


@receiver(post_save, sender=PaymentLog)
def activate_subscription(sender, instance, created, **kwargs):
    if not created:
        return
    
    # Only act on successful payments
    if instance.status == "SUCCESS":
        try:
            # Get user’s chosen plan (e.g., via payload)
            plan_id = instance.payload.get("plan_id")
            if not plan_id:
                return
            
            from .models import SubscriptionPlan, UserSubscription
            plan = SubscriptionPlan.objects.get(id=plan_id)

            start_date = timezone.now()
            end_date = start_date + timezone.timedelta(days=plan.duration_days)

            # Create or update subscription
            sub, _ = UserSubscription.objects.update_or_create(
                user=instance.user,
                defaults={
                    "plan": plan,
                    "start_at": start_date,
                    "end_at": end_date,
                    "is_active": True,
                },
            )
        except Exception as e:
            print("Subscription activation failed:", e)
