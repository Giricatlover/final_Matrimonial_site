from django.urls import path
from .views import (
    ProfileListCreateView,
    ProfileDetailView,
    PhotoUploadView,
    PhotoDeleteView,
    profile_list_page,
    profile_detail_page,
    send_connection_request,
)

app_name = "profiles"

urlpatterns = [
    path("", ProfileListCreateView.as_view(), name="profile-list"),
    path("page/", profile_list_page, name="profile-list-page"),
    path("page/<int:pk>/", profile_detail_page, name="profile-detail-page"),
    path("<int:pk>/", ProfileDetailView.as_view(), name="profile-detail"),
    path("photos/upload/", PhotoUploadView.as_view(), name="photo-upload"),
    path("photos/<int:pk>/", PhotoDeleteView.as_view(), name="photo-delete"),
    path("page/<int:pk>/contact/", send_connection_request, name="send-request"),
]

