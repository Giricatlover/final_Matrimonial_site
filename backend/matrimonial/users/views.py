# E:\Matrimonial_site\Matrimonial_site\matrimonial\users\views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.reverse import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .serializers import MeSerializer

class UsersIndexView(APIView):
    permission_classes = [permissions.AllowAny]
    def get(self, request, format=None):
        return Response({
            "signup":       reverse("auth-signup",  request=request),
            "login":        reverse("auth-login",   request=request),
            "token_refresh":reverse("token-refresh",request=request),
            "me":           reverse("auth-me",      request=request),
            "otp_request":  reverse("otp-request",  request=request),
            "otp_verify":   reverse("otp-verify",   request=request),
        })

class SignupView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        User = get_user_model()
        username = request.data.get("username") or request.data.get("email") or request.data.get("mobile")
        email    = request.data.get("email")
        password = request.data.get("password")

        if not username or not password:
            return Response({"detail": "username/email and password required"}, status=400)
        try:
            validate_password(password)
        except Exception as e:
            # e is an iterable of error messages
            return Response({"detail": " ".join(map(str, e))}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({"detail": "user already exists"}, status=400)

        user = User.objects.create_user(username=username, email=email, password=password)
        return Response({"id": user.id, "username": user.username, "email": user.email}, status=201)

class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(MeSerializer(request.user).data)

    def patch(self, request):
        ser = MeSerializer(request.user, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    def put(self, request):
        ser = MeSerializer(request.user, data=request.data, partial=False)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

class OtpRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        # TODO: integrate MSG91/Twilio here
        return Response({"sent": True})

class OtpVerifyView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        # TODO: verify OTP here
        return Response({"verified": True})
