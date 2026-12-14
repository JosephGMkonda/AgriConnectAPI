from django.db import models


class Trend(models.Model):
    title = models.CharField(max_length=255)
    meta = models.CharField(max_length=255, blank=True)
    icon = models.CharField(max_length=100, default='trending-up-outline')
    link = models.CharField(max_length=500, blank=True)
    category = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
