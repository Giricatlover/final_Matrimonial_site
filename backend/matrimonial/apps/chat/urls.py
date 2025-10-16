from django.urls import path
from .views import ThreadMessagesView

app_name = "chat"

urlpatterns = [
    # Fetch or send messages with a given user
    path("threads/<int:user_id>/", ThreadMessagesView.as_view(), name="chat-thread"),
]
