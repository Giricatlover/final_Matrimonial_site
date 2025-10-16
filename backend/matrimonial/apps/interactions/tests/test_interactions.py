from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from apps.profiles.models import Profile
from apps.interactions.models import Like, Shortlist, ConnectionRequest

User = get_user_model()


class TestLikeAndShortlist(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="user1", password="pass123")
        self.user2 = User.objects.create_user(username="user2", password="pass123")

        # ✅ Profiles require age
        self.profile1 = Profile.objects.create(user=self.user1, age=25)
        self.profile2 = Profile.objects.create(user=self.user2, age=30)

        self.client.login(username="user1", password="pass123")

    def test_like_profile(self):
        """user1 can like user2"""
        url = "/api/interactions/likes/"
        response = self.client.post(
            "/api/interactions/likes/",
            {"target_profile_id": self.profile2.id}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Like.objects.filter(user=self.user1, target_profile=self.profile2).exists())

    def test_cannot_duplicate_like(self):
        """cannot like the same profile twice"""
        Like.objects.create(user=self.user1, target_profile=self.profile2)
        url = "/api/interactions/likes/"
        response = self.client.post(
            "/api/interactions/likes/",
            {"target_profile_id": self.profile2.id}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_shortlist_profile(self):
        """user1 can shortlist user2"""
        url = "/api/interactions/shortlists/"
        response = self.client.post(
            "/api/interactions/shortlists/",
            {"target_profile_id": self.profile2.id}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Shortlist.objects.filter(user=self.user1, target_profile=self.profile2).exists())

    def test_cannot_duplicate_shortlist(self):
        """cannot shortlist the same profile twice"""
        Shortlist.objects.create(user=self.user1, target_profile=self.profile2)
        url = "/api/interactions/shortlists/"
        response = self.client.post(
            "/api/interactions/shortlists/",
            {"target_profile_id": self.profile2.id}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TestConnectionRequestCreate(APITestCase):
    def setUp(self):
        self.sender = User.objects.create_user(username="sender", password="pass123")
        self.receiver = User.objects.create_user(username="receiver", password="pass123")
        self.sender_profile = Profile.objects.create(user=self.sender, age=26)
        self.receiver_profile = Profile.objects.create(user=self.receiver, age=28)
        self.client.login(username="sender", password="pass123")

    def test_send_connection_request(self):
        """sender can send connection request to receiver"""
        url = "/api/interactions/connections/"
        data = {"receiver_user_id": self.receiver.id, "message": "Hi!"}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(ConnectionRequest.objects.filter(sender=self.sender, receiver=self.receiver).exists())

    def test_cannot_duplicate_request(self):
        """duplicate requests are blocked"""
        ConnectionRequest.objects.create(sender=self.sender, receiver=self.receiver)
        url = "/api/interactions/connections/"
        data = {"receiver_user_id": self.receiver.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
