from django.contrib import admin
from .models import Purchase


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['reference', 'user', 'course', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['reference', 'paystack_reference', 'user__username', 'user__email', 'course__title']
    readonly_fields = ['id', 'reference', 'created_at', 'updated_at']
    fieldsets = (
        ('Purchase Information', {
            'fields': ('id', 'user', 'course', 'amount', 'status')
        }),
        ('Payment Details', {
            'fields': ('reference', 'paystack_reference')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
