from rest_framework.views import APIView 
from rest_framework import permissions, views
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from apps.profiles.models import Profile

User = get_user_model()  # ← use the active user model (built-in auth.User)

class IsStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)

def _to_bool(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() in {"1", "true", "yes", "y", "on"}
    return bool(v)

class PendingProfilesView(views.APIView):
    permission_classes = [IsStaff]
    def get(self, request):
        data = list(
            Profile.objects
            .filter(is_approved=False)
            .values("id", "user__username", "city", "age", "education")
        )
        return Response(data)

class ApproveProfileView(views.APIView):
    permission_classes = [IsStaff]
    def patch(self, request, pk):
        approved = _to_bool(request.data.get("is_approved"))
        Profile.objects.filter(pk=pk).update(is_approved=approved)
        return Response({"id": pk, "is_approved": approved})

class BanUserView(views.APIView):
    permission_classes = [IsStaff]
    def post(self, request, user_id):
        User.objects.filter(pk=user_id).update(is_active=False)
        return Response({"user_id": user_id, "banned": True})
