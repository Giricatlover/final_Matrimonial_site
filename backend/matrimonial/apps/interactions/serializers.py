from rest_framework import serializers
from .models import Like, Shortlist, ConnectionRequest

class LikeSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    target_name = serializers.CharField(source="target_profile.user.full_name", read_only=True)

    class Meta:
        model = Like
        fields = ["id", "user", "user_name", "target_profile", "target_name", "created_at"]


class ShortlistSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    target_name = serializers.CharField(source="target_profile.user.full_name", read_only=True)

    class Meta:
        model = Shortlist
        fields = ["id", "user", "user_name", "target_profile", "target_name", "created_at"]


class ConnectionRequestSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender.full_name", read_only=True)
    receiver_name = serializers.CharField(source="receiver.full_name", read_only=True)

    class Meta:
        model = ConnectionRequest
        fields = ["id", "sender", "sender_name", "receiver", "receiver_name", "status", "message", "created_at"]
