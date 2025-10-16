from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()

class MeSerializer(serializers.ModelSerializer):
    phone = serializers.CharField(source="profile.phone", allow_blank=True, required=False)

    class Meta:
        model = User
        fields = ["id", "username", "email", "phone", "last_login", "date_joined"]
        read_only_fields = ["id", "last_login", "date_joined"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("profile", {})
        instance = super().update(instance, validated_data)
        if "phone" in profile_data:
            instance.profile.phone = profile_data["phone"]
            instance.profile.save()
        return instance

