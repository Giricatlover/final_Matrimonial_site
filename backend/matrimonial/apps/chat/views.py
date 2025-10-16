from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from rest_framework.exceptions import ValidationError

from .models import Message
from .serializers import MessageSerializer

User = get_user_model()


class ThreadMessagesView(generics.ListCreateAPIView):
    """
    Handles chat between the logged-in user and another user (user_id in URL).
    - GET  → fetch all messages (auto-creates empty thread if none exist)
    - POST → send a new message, or if no 'text' provided, just ensure thread exists
    """

    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Return all messages between the logged-in user and the given user_id"""
        other_id = self.kwargs["user_id"]
        me = self.request.user.user_id
        return (
            Message.objects.filter(
                sender_id__in=[me, other_id],
                receiver_id__in=[me, other_id]
            ).order_by("created_at")
        )

    def list(self, request, *args, **kwargs):
        """
        Override GET to always return messages (even if thread is empty).
        This makes the frontend happy when it loads chat for the first time.
        """
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        """
        POST: create a message OR initialize thread if no text provided.
        """
        other_id = self.kwargs["user_id"]
        me = request.user

        # prevent self-chat
        if other_id == me.user_id:
            raise ValidationError({"detail": "You cannot message yourself."})

        receiver = get_object_or_404(User, user_id=other_id)

        text = request.data.get("text")

        # 🟢 CASE 1: Empty POST — just ensure thread exists, return simple object
        if not text:
            # Thread = implicit; messages table defines thread via sender/receiver pair
            return Response(
                {"id": None, "message": "Thread ready or existing between users."},
                status=status.HTTP_200_OK,
            )

        # 🟢 CASE 2: Normal message send
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(sender=me, receiver=receiver)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
