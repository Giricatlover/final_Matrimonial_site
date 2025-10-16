from django.urls import path
from .views import PendingProfilesView, ApproveProfileView, BanUserView

app_name = "adminpanel"

urlpatterns = [
    path("profiles/pending", PendingProfilesView.as_view()),
    path("profiles/<int:pk>", ApproveProfileView.as_view()),
    path("users/<int:user_id>/ban", BanUserView.as_view()),
]
