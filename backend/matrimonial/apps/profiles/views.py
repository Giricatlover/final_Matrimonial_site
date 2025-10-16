# apps/profiles/views.py
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404

from .models import Profile, Photo
from .serializers import ProfileSerializer, PhotoSerializer

from rest_framework import serializers

from django.shortcuts import render

from django.core.paginator import Paginator

from apps.interactions.models import ConnectionRequest
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect


def profile_list_page(request):
    profiles = Profile.objects.all()

    # --- Filtering ---
    gender = request.GET.get("gender")
    religion = request.GET.get("religion")
    city = request.GET.get("city")
    q = request.GET.get("q")

    if gender and gender != "all":
        profiles = profiles.filter(gender__iexact=gender)

    if religion and religion != "all":
        profiles = profiles.filter(religion__iexact=religion)

    if city and city != "all":
        profiles = profiles.filter(city__icontains=city)

    if q:
        profiles = profiles.filter(user__full_name__icontains=q)

    return render(request, "profiles/profile_list.html", {"profiles": profiles})

    # --- Pagination (6 per page) ---
    paginator = Paginator(profiles, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "profiles/profile_list.html", {"page_obj": page_obj})


def profile_detail_page(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    return render(request, "profiles/profile_detail.html", {"profile": profile})


def profile_detail_page(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    return render(request, "profiles/profile_detail.html", {"profile": profile})


# List & Create profiles
class ProfileListCreateView(generics.ListCreateAPIView):
    queryset = Profile.objects.all().order_by("-created_at")
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        # prevent duplicate profile per user
        if Profile.objects.filter(user=self.request.user).exists():
            raise serializers.ValidationError("You already have a profile.")
        serializer.save(user=self.request.user)


# Retrieve, Update, Delete a single profile
class ProfileDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]


# Upload a photo
class PhotoUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = PhotoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(profile=request.user.profile)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Delete a photo
class PhotoDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk, *args, **kwargs):
        photo = get_object_or_404(Photo, pk=pk, profile=request.user.profile)
        photo.delete()
        return Response({"message": "Photo deleted"}, status=status.HTTP_204_NO_CONTENT)

@login_required
def send_connection_request(request, pk):
    profile = get_object_or_404(Profile, pk=pk)

    # prevent duplicates (sender → receiver.user)
    if ConnectionRequest.objects.filter(sender=request.user, receiver=profile.user).exists():
        messages.warning(request, "You have already sent a request to this profile.")
    else:
        ConnectionRequest.objects.create(sender=request.user, receiver=profile.user)
        messages.success(request, f"Connection request sent to {profile.user.full_name}!")

    return redirect("profiles:profile-detail-page", pk=pk)

