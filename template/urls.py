from django.urls import path
from . import views

app_name = 'template'

urlpatterns = [
    path('', views.template_list, name='template_list'),
    path('<slug:slug>/', views.template_detail, name='template_detail'),
    path('<slug:template_slug>/purchase/', views.initiate_payment, name='initiate_payment'),
    path('payment/verify/<uuid:purchase_id>/', views.verify_payment, name='verify_payment'),
    path('payment/success/<uuid:purchase_id>/', views.payment_success, name='payment_success'),
    path('payment/failed/<uuid:purchase_id>/', views.payment_failed, name='payment_failed'),
]
