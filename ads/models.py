from django.db import models


class Advertisement(models.Model):
    """Advertisement model for managing ads on the platform"""
    POSITION_CHOICES = [
        ('top_banner', 'Top Banner'),
        ('sidebar', 'Sidebar'),
        ('bottom_banner', 'Bottom Banner'),
        ('in_content', 'In Content'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='ads/', blank=True, null=True)
    link = models.URLField(help_text="URL where the ad should redirect")
    position = models.CharField(max_length=20, choices=POSITION_CHOICES, default='sidebar')
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0, help_text="Higher priority ads are shown first")
    impressions = models.IntegerField(default=0, help_text="Number of times ad was displayed")
    clicks = models.IntegerField(default=0, help_text="Number of times ad was clicked")
    start_date = models.DateTimeField(blank=True, null=True)
    end_date = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', '-created_at']
        verbose_name = 'Advertisement'
        verbose_name_plural = 'Advertisements'

    def __str__(self):
        return f"{self.title} ({self.get_position_display()})"

    def increment_impressions(self):
        """Increment impression count"""
        self.impressions += 1
        self.save(update_fields=['impressions'])

    def increment_clicks(self):
        """Increment click count"""
        self.clicks += 1
        self.save(update_fields=['clicks'])

    def get_ctr(self):
        """Calculate Click-Through Rate"""
        if self.impressions == 0:
            return 0
        return (self.clicks / self.impressions) * 100

    @staticmethod
    def get_active_ad(position):
        """Get the highest priority active ad for a position"""
        from django.utils import timezone
        now = timezone.now()
        
        ads = Advertisement.objects.filter(
            position=position,
            is_active=True
        ).filter(
            models.Q(start_date__isnull=True) | models.Q(start_date__lte=now)
        ).filter(
            models.Q(end_date__isnull=True) | models.Q(end_date__gte=now)
        ).order_by('-priority', '-created_at')
        
        return ads.first()
