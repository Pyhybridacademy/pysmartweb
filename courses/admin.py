from django.contrib import admin
from .models import Course, Lesson


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ['title', 'youtube_url', 'duration', 'is_free', 'order']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'price', 'is_free', 'is_published', 'created_at']
    list_filter = ['is_free', 'is_published', 'created_at']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [LessonInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'thumbnail')
        }),
        ('Pricing', {
            'fields': ('price', 'is_free')
        }),
        ('Publishing', {
            'fields': ('is_published', 'order')
        }),
    )
    
    class Media:
        css = {
            'all': ('https://cdn.ckeditor.com/ckeditor5/34.0.0/classic/ckeditor.css',)
        }


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'duration', 'is_free', 'order', 'created_at']
    list_filter = ['course', 'is_free', 'created_at']
    search_fields = ['title', 'description', 'course__title']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['order']
    fieldsets = (
        ('Basic Information', {
            'fields': ('course', 'title', 'slug', 'description')
        }),
        ('Video', {
            'fields': ('youtube_url', 'duration')
        }),
        ('Settings', {
            'fields': ('is_free', 'order')
        }),
    )
    
    class Media:
        css = {
            'all': ('https://cdn.ckeditor.com/ckeditor5/34.0.0/classic/ckeditor.css',)
        }
