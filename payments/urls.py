from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('initiate/<slug:course_slug>/', views.initiate_payment, name='initiate_payment'),
    path('verify/<uuid:purchase_id>/', views.verify_payment, name='verify_payment'),
    path('success/<uuid:purchase_id>/', views.payment_success, name='payment_success'),
    path('failed/<uuid:purchase_id>/', views.payment_failed, name='payment_failed'),
]
