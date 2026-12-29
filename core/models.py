from django.db import models
from django.contrib.auth.models import User


class GeneratedImage(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='generated_images'
    )

    image_url = models.TextField()

    prompt = models.TextField(blank=True, null=True)

    style = models.CharField(max_length=100, blank=True, default='')

    ratio = models.CharField(max_length=30, blank=True, default='')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.created_at}"