
from django.db import models
from django.contrib.auth.models import User


class Dataset(models.Model):
    name = models.CharField(max_length=200)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Image(models.Model):
    dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        related_name="images"
    )
    image = models.ImageField(upload_to="dataset_images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    AI_SCAN_STATUS = [
        ('pending', 'Pending'),
        ('scanned', 'Scanned'),
        ('failed', 'Failed'),
    ]

    ai_scan_status = models.CharField(
        max_length=20,
        choices=AI_SCAN_STATUS,
        default='pending'
    )

    ai_scanned_at = models.DateTimeField(
        null=True,
        blank=True
    )
    def __str__(self):
        return self.image.name


class Annotation(models.Model):
    image = models.ForeignKey(
        Image,
        on_delete=models.CASCADE,
        related_name="annotations"
    )
    label = models.CharField(max_length=200)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_current = models.BooleanField(default=True)

    # Object location (normalized coordinates)
    x = models.FloatField(null=True, blank=True)
    y = models.FloatField(null=True, blank=True)
    width = models.FloatField(null=True, blank=True)
    height = models.FloatField(null=True, blank=True)

    # AI suggestion and approval
    is_ai_generated = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=True)

    def __str__(self):
        return self.label
