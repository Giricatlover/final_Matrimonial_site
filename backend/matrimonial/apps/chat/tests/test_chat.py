from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from apps.chat.models import Message

User = get_user_model()


class TestChatThreads(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="alice", password="pass123")
        self.user2 = User.objects.create_user(username="bob", password="pass123")

    def test_send_message(self):
        """user1 can send a message to user2"""
        self.client.login(username="alice", password="pass123")
        url = f"/api/chat/threads/{self.user2.id}/"
        data = {"text": "Hello Bob!"}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Message.objects.filter(sender=self.user1, receiver=self.user2, text="Hello Bob!").exists()
        )

    def test_list_messages(self):
        """conversation history between user1 and user2 is returned"""
        Message.objects.create(sender=self.user1, receiver=self.user2, text="Hi Bob!")
        Message.objects.create(sender=self.user2, receiver=self.user1, text="Hey Alice!")

        self.client.login(username="alice", password="pass123")
        url = f"/api/chat/threads/{self.user2.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        texts = [m["text"] for m in response.json()]
        self.assertIn("Hi Bob!", texts)
        self.assertIn("Hey Alice!", texts)

    def test_cannot_message_self(self):
        """user cannot send a message to themselves"""
        self.client.login(username="alice", password="pass123")
        url = f"/api/chat/threads/{self.user1.id}/"
        response = self.client.post(url, {"text": "Talking to myself?"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthorized_access(self):
        """unauthenticated users cannot access chat"""
        url = f"/api/chat/threads/{self.user2.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

