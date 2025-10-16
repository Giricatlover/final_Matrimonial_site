# E:\...\matrimonial\apps\accounts\urls.py
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, MeView, OTPRequestView, OTPVerifyView, CustomTokenObtainPairView

from django.http import JsonResponse

app_name = "accounts"

def users_root(request):
    return JsonResponse({
        "message": "Users API root",
        "endpoints": [
            "signup/", "login/", "token/refresh/", "me/", "otp/request/", "otp/verify/"
        ]
    })

urlpatterns = [
    path("", users_root),
    path("signup/", RegisterView.as_view(), name="auth-signup"),
    path("login/", CustomTokenObtainPairView.as_view(), name="auth-login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("otp/request/", OTPRequestView.as_view(), name="otp-request"),
    path("otp/verify/", OTPVerifyView.as_view(), name="otp-verify"),
]


