from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
import re


class Course(models.Model):
    """Course model for managing courses"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = CKEditor5Field('Description', config_name='extends')
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_free = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    order = models.IntegerField(default=0, help_text="Order in which courses appear")

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_lessons(self):
        """Get all lessons for this course ordered by order field"""
        return self.lessons.all().order_by('order')

    def user_has_access(self, user):
        """Check if user has access to this course"""
        if self.is_free:
            return True
        if not user.is_authenticated:
            return False
        # Check if user has purchased this course
        from payments.models import Purchase
        return Purchase.objects.filter(
            user=user,
            course=self,
            status='completed'
        ).exists()


class Lesson(models.Model):
    """Lesson model for course content"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, blank=True)
    description = CKEditor5Field('Description', config_name='extends', blank=True)
    youtube_url = models.URLField(help_text="YouTube video URL or Video ID")
    duration = models.CharField(max_length=20, blank=True, help_text="e.g., 15:30")
    is_free = models.BooleanField(default=False, help_text="Free preview lesson")
    order = models.IntegerField(default=0, help_text="Order within the course")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'created_at']
        verbose_name = 'Lesson'
        verbose_name_plural = 'Lessons'
        unique_together = ['course', 'slug']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_youtube_video_id(self):
        """Extract YouTube video ID from various URL formats"""
        url = self.youtube_url.strip()
        
        # If it's already just a video ID (11 characters, alphanumeric with - and _)
        if re.match(r'^[a-zA-Z0-9_-]{11}$', url):
            return url
        
        # Pattern for youtube.com/watch?v=VIDEO_ID
        match = re.search(r'(?:youtube\.com\/watch\?v=|youtube\.com\/watch\?.*&v=)([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        # Pattern for youtu.be/VIDEO_ID
        match = re.search(r'youtu\.be\/([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        # Pattern for youtube.com/embed/VIDEO_ID
        match = re.search(r'youtube\.com\/embed\/([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        # Pattern for youtube.com/v/VIDEO_ID
        match = re.search(r'youtube\.com\/v\/([a-zA-Z0-9_-]{11})', url)
        if match:
            return match.group(1)
        
        return None

    def get_youtube_embed_url(self):
        """Convert YouTube URL to embed URL with privacy-enhanced mode"""
        video_id = self.get_youtube_video_id()
        if video_id:
            # Using youtube-nocookie.com for privacy-enhanced mode
            return f"https://www.youtube-nocookie.com/embed/{video_id}?rel=0"
        return None

    def user_has_access(self, user):
        """Check if user has access to this lesson"""
        if self.is_free:
            return True
        return self.course.user_has_access(user)
