from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.shortcuts import render

from apps.accounts.social_views import GoogleLogin

def home(request):
    return render(request, "home.html")

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("api/accounts/", include("apps.accounts.urls", namespace="accounts")),
    path("api/profiles/", include(("apps.profiles.urls", "profiles"), namespace="profiles_api")),
    path("profiles/", include(("apps.profiles.urls", "profiles"), namespace="profiles_web")),
    path("api/interactions/", include(("apps.interactions.urls", "interactions"), namespace="interactions")),
    path("api/chat/", include(("apps.chat.urls", "chat"), namespace="chat")),
    path("api/payments/", include(("apps.payments.urls", "payments"), namespace="payments")),
    path("api/admin/", include(("apps.adminpanel.urls", "adminpanel"), namespace="adminpanel")),
    path("api/users/", include(("apps.accounts.urls", "accounts"), namespace="accounts")),
    path("api/browse/", include("rest_framework.urls")),
    path("api/auth/", include("dj_rest_auth.urls")),
    path("api/auth/registration/", include("dj_rest_auth.registration.urls")),
    path("api/auth/social/", include("allauth.socialaccount.urls")),
    # core/urls.py
    path("api/auth/social/login/google/", GoogleLogin.as_view(), name="google_login"),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)