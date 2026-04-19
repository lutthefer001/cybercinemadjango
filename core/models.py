from django.db import models

class DownloadHistory(models.Model):
    title = models.CharField(max_length=500)
    original_url = models.URLField()
    thumbnail_url = models.URLField(blank=True, null=True)
    duration = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ['-created_at']
