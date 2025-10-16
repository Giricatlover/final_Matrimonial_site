from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta

from .models import PaymentLog, SubscriptionPlan, UserSubscription


@receiver(post_save, sender=PaymentLog)
def activate_subscription(sender, instance, created, **kwargs):
    """
    When a payment succeeds, create or update the user's subscription.
    """
    # Only act on new successful payments
    if not created or instance.status != "SUCCESS":
        return

    try:
        # Expecting plan_id in payload (e.g., {"plan_id": 1})
        plan_id = instance.payload.get("plan_id")
        if not plan_id:
            return

        plan = SubscriptionPlan.objects.get(id=plan_id)

        start_date = timezone.now()
        end_date = start_date + timedelta(days=plan.duration_days)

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
        print(f"✅ Subscription activated for {instance.user} on plan {plan.name}")

    except Exception as e:
        print("❌ Subscription activation failed:", e)
