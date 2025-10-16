from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import views, status, permissions
from rest_framework.response import Response
from rest_framework.parsers import JSONParser, FormParser, MultiPartParser
from django.contrib.auth import get_user_model

from .models import Like, Shortlist, ConnectionRequest
from apps.profiles.models import Profile

User = get_user_model()


# ----------------------------
# Like a profile
# ----------------------------
class LikeCreateView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    @transaction.atomic
    def post(self, request):
        pid = request.data.get("target_profile_id")
        if not pid:
            return Response({"detail": "target_profile_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        profile = get_object_or_404(Profile, pk=pid)

        if Like.objects.filter(user=request.user, target_profile=profile).exists():
            return Response({"detail": "Already liked"}, status=status.HTTP_400_BAD_REQUEST)

        obj = Like.objects.create(user=request.user, target_profile=profile)
        return Response(
            {"detail": "liked", "id": obj.id, "target_profile": profile.id},
            status=status.HTTP_201_CREATED,
        )


# ----------------------------
# Shortlist a profile
# ----------------------------
class ShortlistCreateView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    @transaction.atomic
    def post(self, request):
        pid = request.data.get("target_profile_id")
        if not pid:
            return Response({"detail": "target_profile_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        profile = get_object_or_404(Profile, pk=pid)

        if Shortlist.objects.filter(user=request.user, target_profile=profile).exists():
            return Response({"detail": "Already shortlisted"}, status=status.HTTP_400_BAD_REQUEST)

        obj = Shortlist.objects.create(user=request.user, target_profile=profile)
        return Response(
            {"detail": "shortlisted", "id": obj.id, "target_profile": profile.id},
            status=status.HTTP_201_CREATED,
        )


# ----------------------------
# Send Interest / Connection request
# Supports both receiver_user_id and target_profile_id
# ----------------------------
class InterestCreateView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    @transaction.atomic
    def post(self, request):
        pid = request.data.get("target_profile_id")
        rid = request.data.get("receiver_user_id")
        msg = request.data.get("message", "")

        if not pid and not rid:
            return Response(
                {"detail": "target_profile_id or receiver_user_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if pid:
            profile = get_object_or_404(Profile, pk=pid)
            receiver = profile.user
        else:
            receiver = get_object_or_404(User, pk=rid)

        if ConnectionRequest.objects.filter(sender=request.user, receiver=receiver).exists():
            return Response({"detail": "Request already exists"}, status=status.HTTP_400_BAD_REQUEST)

        obj = ConnectionRequest.objects.create(sender=request.user, receiver=receiver, message=msg)

        return Response(
            {"detail": "connection request sent", "id": obj.id, "status": obj.status},
            status=status.HTTP_201_CREATED,
        )


# ----------------------------
# Update Interest (accept / decline)
# ----------------------------
class InterestUpdateView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    @transaction.atomic
    def patch(self, request, pk):
        cr = get_object_or_404(ConnectionRequest, pk=pk, receiver=request.user)
        status_val = request.data.get("status")

        if status_val not in (ConnectionRequest.ACCEPTED, ConnectionRequest.DECLINED):
            return Response(
                {"detail": "status must be 'accepted' or 'declined'"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if cr.status != ConnectionRequest.PENDING:
            return Response(
                {"detail": f"Request already {cr.status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cr.status = status_val
        cr.save(update_fields=["status"])
        return Response({"detail": "updated", "id": cr.id, "status": cr.status}, status=status.HTTP_200_OK)


# ----------------------------
# List Interests (sent or received)
# ----------------------------
class InterestListView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        box = request.query_params.get("box", "received")
        if box not in ("received", "sent"):
            return Response({"detail": "box must be 'received' or 'sent'"}, status=status.HTTP_400_BAD_REQUEST)

        qs = request.user.received_requests.all() if box == "received" else request.user.sent_requests.all()

        data = [
            {
                "id": x.id,
                "sender": x.sender_id,
                "sender_name": getattr(x.sender, "full_name", None) or x.sender.email,   # ✅ FIX
                "receiver": x.receiver_id,
                "receiver_name": getattr(x.receiver, "full_name", None) or x.receiver.email,  # ✅ FIX
                "status": x.status,
                "message": x.message,
                "created_at": x.created_at,
            }
            for x in qs.order_by("-created_at")
        ]
        return Response(data, status=status.HTTP_200_OK)
