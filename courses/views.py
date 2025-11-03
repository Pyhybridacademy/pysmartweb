from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Course, Lesson


def course_list(request):
    """List all published courses"""
    courses = Course.objects.filter(is_published=True)
    context = {
        'courses': courses,
    }
    return render(request, 'courses/course_list.html', context)


def course_detail(request, slug):
    """Course detail page with lessons"""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    lessons = course.get_lessons()
    user_has_access = course.user_has_access(request.user)
    
    context = {
        'course': course,
        'lessons': lessons,
        'user_has_access': user_has_access,
    }
    return render(request, 'courses/course_detail.html', context)


def lesson_detail(request, course_slug, lesson_slug):
    """Lesson detail page with video player"""
    course = get_object_or_404(Course, slug=course_slug, is_published=True)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)
    
    # Check if user has access
    if not lesson.user_has_access(request.user):
        messages.error(request, 'You need to purchase this course to access this lesson.')
        return redirect('courses:course_detail', slug=course_slug)
    
    # Get all lessons for navigation
    all_lessons = course.get_lessons()
    current_index = list(all_lessons).index(lesson)
    
    # Get previous and next lessons
    previous_lesson = all_lessons[current_index - 1] if current_index > 0 else None
    next_lesson = all_lessons[current_index + 1] if current_index < len(all_lessons) - 1 else None
    
    context = {
        'course': course,
        'lesson': lesson,
        'all_lessons': all_lessons,
        'previous_lesson': previous_lesson,
        'next_lesson': next_lesson,
    }
    return render(request, 'courses/lesson_detail.html', context)
