from django.db import models
from django.conf import settings
from PIL import Image, ImageFilter


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    # Core details
    age = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=16)

    # Matrimonial-specific fields
    marital_status = models.CharField(
        max_length=20,
        choices=[
            ("single", "Single"),
            ("divorced", "Divorced"),
            ("widowed", "Widowed"),
        ],
        default="single"
    )
    religion = models.CharField(max_length=100, blank=True, null=True)
    caste = models.CharField(max_length=100, blank=True, null=True)
    mother_tongue = models.CharField(max_length=40, blank=True)

    # Location
    city = models.CharField(max_length=80, blank=True)
    state = models.CharField(max_length=80, blank=True)
    country = models.CharField(max_length=80, blank=True)

    # Education & work
    education = models.CharField(max_length=255, blank=True, null=True)
    occupation = models.CharField(max_length=255, blank=True, null=True)
    income = models.CharField(max_length=40, blank=True)
    lifestyle = models.CharField(max_length=120, blank=True)

    # Physical attributes
    height = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        blank=True,
        null=True,
        help_text="Height in cm"
    )

    # System fields
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return f"{self.user.full_name or self.user.email}"


class Photo(models.Model):
    PRIVACY = (
        ("public", "Public"),
        ("blur", "Blur"),
        ("private", "Private"),
    )
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="photos/")
    privacy = models.CharField(max_length=10, choices=PRIVACY, default="public")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.privacy == "blur" and self.image:
            p = self.image.path
            img = Image.open(p).filter(ImageFilter.GaussianBlur(12))
            img.save(p)

    def __str__(self):
        return f"{self.profile.user.full_name} - {self.privacy}"
