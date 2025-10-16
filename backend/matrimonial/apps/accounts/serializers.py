# E:\...\matrimonial\apps\accounts\serializers.py
from django.contrib.auth import get_user_model
from rest_framework import serializers

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["full_name", "email", "password"]

    def validate_email(self, value):
        if value and User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already in use.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class MeSerializer(serializers.ModelSerializer):
    # If you added a Profile with phone, expose it like this:
    phone = serializers.CharField(source="profile.phone", allow_blank=True, required=False)

    class Meta:
        model = User
        fields = ["user_id", "full_name", "email", "phone", "last_login", "created_at"]
        read_only_fields = ["user_id", "last_login", "created_at"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("profile", {})
        instance = super().update(instance, validated_data)
        if "phone" in profile_data:
            instance.profile.phone = profile_data["phone"]
            instance.profile.save()
        return instance


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    # tell SimpleJWT to use "email" instead of "username"
    username_field = "email"
