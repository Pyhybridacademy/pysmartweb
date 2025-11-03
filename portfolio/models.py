# portfolio/models.py
from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field

class Portfolio(models.Model):
    """Portfolio model to showcase built websites"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = CKEditor5Field('Description', config_name='extends')
    
    # Main image/thumbnail
    thumbnail = models.ImageField(upload_to='portfolio/thumbnails/', blank=True, null=True)
    
    # Additional images (optional)
    image_1 = models.ImageField(upload_to='portfolio/images/', blank=True, null=True)
    image_2 = models.ImageField(upload_to='portfolio/images/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='portfolio/images/', blank=True, null=True)
    
    # Project details
    project_url = models.URLField(help_text="Live project URL", blank=True)
    github_url = models.URLField(help_text="GitHub repository URL", blank=True)
    
    # Categorization
    tags = models.CharField(
        max_length=500, 
        help_text="Comma-separated tags (e.g., Django, E-commerce, Responsive)"
    )
    
    # Project metadata
    client = models.CharField(max_length=200, blank=True, help_text="Client name (if applicable)")
    project_date = models.DateField(help_text="Project completion date")
    
    # Publishing
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    order = models.IntegerField(default=0, help_text="Order in which portfolio items appear")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', '-project_date']
        verbose_name = 'Portfolio'
        verbose_name_plural = 'Portfolio'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_tags_list(self):
        """Convert comma-separated tags to list"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',')]
        return []

    def get_additional_images(self):
        """Get list of additional images that exist"""
        images = []
        for field in [self.image_1, self.image_2, self.image_3]:
            if field and hasattr(field, 'url'):
                images.append(field)
        return images