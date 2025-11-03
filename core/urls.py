from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('service_list/', views.service_list, name='service_list'),
    path('custom-website-development/', views.custom_development, name='custom_development'),
    path('tutoring-coaching/', views.tutoring_coaching, name='tutoring_coaching'),
    path('courses/', views.courses_service, name='courses_service'),
    path('templates/', views.templates_service, name='templates_service'),
    path('contact/', views.service_contact, name='service_contact'),
]
