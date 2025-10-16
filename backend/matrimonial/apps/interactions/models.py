from django.db import models
from django.conf import settings
from apps.profiles.models import Profile

class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes")
    target_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="liked_by")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: unique_together = ("user","target_profile")

    def __str__(self):
        return f"{self.user.full_name} likes {self.target_profile.user.full_name}"

class Shortlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shortlists")
    target_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="shortlisted_by")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: unique_together = ("user","target_profile")

    def __str__(self):
        return f"{self.user.full_name} shortlisted {self.target_profile.user.full_name}"

class ConnectionRequest(models.Model):
    PENDING, ACCEPTED, DECLINED = "pending","accepted","declined"
    STATUS_CHOICES = ((PENDING,PENDING),(ACCEPTED,ACCEPTED),(DECLINED,DECLINED))
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_requests")
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_requests")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    message = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: unique_together = ("sender","receiver")

    def __str__(self):
        return f"{self.sender.full_name} → {self.receiver.full_name} ({self.status})"
