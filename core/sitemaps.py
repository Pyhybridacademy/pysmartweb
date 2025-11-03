from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from courses.models import Course


class StaticViewSitemap(Sitemap):
    """Sitemap for static pages"""
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        return ['core:home', 'core:about', 'courses:course_list']

    def location(self, item):
        return reverse(item)


class CourseSitemap(Sitemap):
    """Sitemap for course pages"""
    changefreq = 'weekly'
    priority = 0.9

    def items(self):
        return Course.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse('courses:course_detail', args=[obj.slug])
