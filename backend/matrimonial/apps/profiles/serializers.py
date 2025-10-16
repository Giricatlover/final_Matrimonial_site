from rest_framework import serializers
from .models import Profile, Photo

class PhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Photo
        fields = ["id","image","privacy","created_at"]

class ProfileSerializer(serializers.ModelSerializer):
    photos = PhotoSerializer(many=True, read_only=True)
    user_full_name = serializers.CharField(source="user.full_name", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Profile
        fields = [
            "id", "user", "user_full_name", "user_email",
            "age", "gender", "religion", "caste", "mother_tongue",
            "city", "state", "country", "education", "occupation",
            "income", "lifestyle", "is_approved",
            "created_at", "updated_at", "photos"
        ]
        read_only_fields = ["user", "is_approved"]


