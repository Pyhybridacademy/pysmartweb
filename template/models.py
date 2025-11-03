from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field


class Template(models.Model):
    """Template model for Django project templates"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = CKEditor5Field('Description', config_name='extends')
    thumbnail = models.ImageField(upload_to='templates/thumbnails/', blank=True, null=True)
    
    # Template specific fields
    hosting_instructions = CKEditor5Field('Hosting Instructions', config_name='extends', help_text="Step-by-step guide to host this template")
    demo_video_url = models.URLField(help_text="YouTube demo video URL", blank=True)
    download_link = models.URLField(help_text="Link to download the template (e.g., GitHub, Google Drive)")
    
    # Features and tech stack
    features = CKEditor5Field('Features', config_name='extends', help_text="Key features of this template")
    tech_stack = models.CharField(max_length=500, help_text="Technologies used (e.g., Django, TailwindCSS, PostgreSQL)")
    
    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_free = models.BooleanField(default=False)
    
    # Publishing
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    order = models.IntegerField(default=0, help_text="Order in which templates appear")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = 'Template'
        verbose_name_plural = 'Templates'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_youtube_video_id(self):
        """Extract YouTube video ID from various URL formats"""
        import re
        url = self.demo_video_url.strip()
        
        if re.match(r'^[a-zA-Z0-9_-]{11}$', url):
            return url
        
        match = re.search(r'(?:youtube\.com\/watch\?v=|youtube\.com\/watch\?.*&v=)([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        match = re.search(r'youtu\.be\/([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        match = re.search(r'youtube\.com\/embed\/([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        return None

    def get_youtube_embed_url(self):
        """Convert YouTube URL to embed URL"""
        video_id = self.get_youtube_video_id()
        if video_id:
            return f"https://www.youtube-nocookie.com/embed/{video_id}?rel=0"
        return None

    def user_has_access(self, user):
        """Check if user has purchased this template"""
        if self.is_free:
            return True
        if not user.is_authenticated:
            return False
        from .models import TemplatePurchase
        return TemplatePurchase.objects.filter(
            user=user,
            template=self,
            status='completed'
        ).exists()


class TemplatePurchase(models.Model):
    """Purchase model for tracking template purchases"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=__import__('uuid').uuid4, editable=False)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='template_purchases')
    template = models.ForeignKey(Template, on_delete=models.CASCADE, related_name='purchases')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    reference = models.CharField(max_length=100, unique=True, blank=True)
    paystack_reference = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Template Purchase'
        verbose_name_plural = 'Template Purchases'

    def __str__(self):
        return f"{self.user.username} - {self.template.title} - {self.status}"

    def save(self, *args, **kwargs):
        if not self.reference:
            import uuid
            self.reference = f"TPL-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)
