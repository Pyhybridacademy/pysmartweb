# portfolio/admin.py
from django.contrib import admin
from .models import Portfolio

@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ['title', 'client', 'project_date', 'is_published', 'is_featured', 'order']
    list_filter = ['is_published', 'is_featured', 'project_date']
    search_fields = ['title', 'client', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_published', 'is_featured', 'order']