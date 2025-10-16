from django.urls import path
from .views import (
    LikeCreateView, ShortlistCreateView,
    InterestCreateView, InterestUpdateView, InterestListView,
)

app_name = "interactions"

urlpatterns = [
    path("likes/", LikeCreateView.as_view(), name="like-create"),
    path("shortlists/", ShortlistCreateView.as_view(), name="shortlist-create"),
    path("connections/", InterestCreateView.as_view(), name="connection-create"),
    path("connections/<int:pk>/", InterestUpdateView.as_view(), name="connection-update"),
    path("connections/list/", InterestListView.as_view(), name="connection-list"),
]

