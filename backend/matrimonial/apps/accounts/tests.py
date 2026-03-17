from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

class AccountsTests(APITestCase):
    def test_register_user(self):
        """✅ Check signup API"""
        url = reverse('accounts:auth-signup')
        data = {
            "full_name": "Demo User",  # ✅ required field name fixed
            "email": "demo@example.com",
            "password": "TestPass123!"
        }
        response = self.client.post(url, data)
        print("Response:", response.data)  # optional, helps if it fails
        self.assertIn(response.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_login_user(self):
        """✅ Check login API"""
        user = User.objects.create_user(
            email="demo2@example.com",
            full_name="Demo User",
            password="TestPass123!"
        )
        url = reverse('accounts:auth-login')
        data = {"email": "demo2@example.com", "password": "TestPass123!"}
        response = self.client.post(url, data)
        print("Response:", response.data)  # optional
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
