# core/views.py
from django.shortcuts import render
from courses.models import Course
from template.models import Template
from portfolio.models import Portfolio  # Add this import
from ads.models import Advertisement
# services/views.py
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings

def service_list(request):
    """Main services page showcasing all services"""
    context = {
        'title': 'Our Services - Web Development & Digital Solutions',
        'description': 'Professional web development, tutoring, courses, and premium templates. Complete digital solutions for your business growth.',
    }
    return render(request, 'services/service_list.html', context)

def custom_development(request):
    """Custom website development service page"""
    context = {
        'title': 'Custom Website Development - PySmartAcademy',
        'description': 'Professional custom website development services. Responsive, scalable web solutions built with Django, React, and modern technologies.',
    }
    return render(request, 'services/custom_development.html', context)

def tutoring_coaching(request):
    """Tutoring and coaching service page"""
    context = {
        'title': 'Web Development Tutoring & Coaching - PySmartAcademy',
        'description': 'Personalized web development tutoring and coaching. Learn Django, Python, React, and modern web technologies with expert guidance.',
    }
    return render(request, 'services/tutoring_coaching.html', context)

def courses_service(request):
    """Courses service page"""
    context = {
        'title': 'Web Development Courses - PySmartAcademy',
        'description': 'Comprehensive web development courses. Master Django, Python, frontend technologies, and build real-world projects.',
    }
    return render(request, 'services/courses.html', context)

def templates_service(request):
    """Templates service page"""
    context = {
        'title': 'Premium Website Templates - PySmartAcademy',
        'description': 'Professional, ready-to-use website templates. Django templates, React components, and complete web solutions for rapid development.',
    }
    return render(request, 'services/templates.html', context)

def service_contact(request):
    """Service contact form"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        service = request.POST.get('service')
        message = request.POST.get('message')
        
        # Send email
        subject = f'Service Inquiry: {service} - {name}'
        email_message = f"""
        New service inquiry from {name} ({email})
        
        Service: {service}
        
        Message:
        {message}
        
        ---
        This message was sent from the PySmartAcademy services contact form.
        """
        
        try:
            send_mail(
                subject,
                email_message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_EMAIL],
                fail_silently=False,
            )
            messages.success(request, 'Thank you for your inquiry! We\'ll get back to you within 24 hours.')
            return redirect('service_list')
        except Exception as e:
            messages.error(request, 'Sorry, there was an error sending your message. Please try again.')
    
    return redirect('service_list')

def home(request):
    featured_courses = Course.objects.filter(is_published=True).order_by('order')[:6]
    featured_templates = Template.objects.filter(is_featured=True, is_published=True).order_by('order')[:3]
    featured_portfolios = Portfolio.objects.filter(is_featured=True, is_published=True).order_by('order')[:3]  # Add this
    
    total_courses = Course.objects.count()
    total_lessons = sum(course.lessons.count() for course in Course.objects.all())
    free_courses = Course.objects.filter(is_free=True).count()
    
    # Get ads
    top_banner_ad = Advertisement.objects.filter(position='top_banner', is_active=True).first()
    banner_ad = Advertisement.objects.filter(position='bottom_banner', is_active=True).first()
    sidebar_ad = Advertisement.objects.filter(position='sidebar', is_active=True).first()
    
    context = {
        'featured_courses': featured_courses,
        'featured_templates': featured_templates,
        'featured_portfolios': featured_portfolios,  # Add this
        'total_courses': total_courses,
        'total_lessons': total_lessons,
        'free_courses': free_courses,
        'top_banner_ad': top_banner_ad,
        'banner_ad': banner_ad,
        'sidebar_ad': sidebar_ad,
    }
    return render(request, 'home.html', context)

def about(request):
    return render(request, 'about.html')
