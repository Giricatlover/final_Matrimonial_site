from rest_framework import serializers
from .models import SubscriptionPlan
class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = ["id","name","price_inr","duration_days"]
