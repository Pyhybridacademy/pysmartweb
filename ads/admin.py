from django.contrib import admin
from .models import Advertisement


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['title', 'position', 'is_active', 'priority', 'impressions', 'clicks', 'get_ctr_display', 'start_date', 'end_date']
    list_filter = ['position', 'is_active', 'created_at']
    search_fields = ['title', 'description']
    list_editable = ['is_active', 'priority']
    readonly_fields = ['impressions', 'clicks', 'get_ctr_display', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Ad Information', {
            'fields': ('title', 'description', 'image', 'link')
        }),
        ('Placement', {
            'fields': ('position', 'priority', 'is_active')
        }),
        ('Schedule', {
            'fields': ('start_date', 'end_date')
        }),
        ('Statistics', {
            'fields': ('impressions', 'clicks', 'get_ctr_display')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    def get_ctr_display(self, obj):
        """Display CTR in admin"""
        return f"{obj.get_ctr():.2f}%"
    get_ctr_display.short_description = 'CTR'
