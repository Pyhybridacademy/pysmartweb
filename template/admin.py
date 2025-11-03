from django.contrib import admin
from .models import Template, TemplatePurchase

@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'is_featured', 'order', 'created_at']
    list_editable = ['is_featured', 'order']
    list_filter = ['is_featured', 'created_at']
    search_fields = ['title', 'description', 'tech_stack']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['order', '-created_at']

@admin.register(TemplatePurchase)
class TemplatePurchaseAdmin(admin.ModelAdmin):
    list_display = ['user', 'template', 'amount', 'reference', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__email', 'template__title', 'reference']
    readonly_fields = ['reference', 'created_at']
    ordering = ['-created_at']
