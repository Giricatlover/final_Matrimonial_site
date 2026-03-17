from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()

class ProfileTests(APITestCase):
    def setUp(self):
        # ✅ Create and authenticate a base user with profile
        self.user = User.objects.create_user(
            email="profileuser@example.com",
            full_name="Profile User",
            password="Test12345!"
        )
        self.client.force_authenticate(user=self.user)

        # ✅ Create one existing profile for testing
        self.profile = Profile.objects.create(
            user=self.user,
            age=24,
            gender="Female",
            religion="Hindu",
            caste="Maratha",
            city="Pune",
            education="BTech",
            occupation="Engineer"
        )

    def test_profile_list(self):
        """✅ GET all profiles"""
        url = reverse('profiles:profile-list')  # include namespace if set in urls.py
        response = self.client.get(url)
        print("LIST:", response.data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(len(response.data) >= 1)

    def test_profile_create(self):
        """✅ POST create new profile for a new user"""
        # 🔹 Create a separate user so duplicate profile error won't occur
        new_user = User.objects.create_user(
            email="newprofile@example.com",
            full_name="New Profile User",
            password="Test12345!"
        )
        self.client.force_authenticate(user=new_user)

        url = reverse('profiles:profile-list')
        data = {
            "age": 26,
            "gender": "Male",
            "religion": "Hindu",
            "caste": "Deshmukh",
            "city": "Mumbai",
            "education": "MBA",
            "occupation": "Manager"
        }
        response = self.client.post(url, data)
        print("CREATE:", response.data)
        self.assertIn(response.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_profile_detail(self):
        """✅ GET single profile detail"""
        url = reverse('profiles:profile-detail', kwargs={'pk': self.profile.id})
        response = self.client.get(url)
        print("DETAIL:", response.data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.profile.id)

    def test_profile_update(self):
        """✅ PATCH update profile"""
        url = reverse('profiles:profile-detail', kwargs={'pk': self.profile.id})
        data = {"city": "Bangalore"}
        response = self.client.patch(url, data)
        print("UPDATE:", response.data)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_202_ACCEPTED])
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.city, "Bangalore")
