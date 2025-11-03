from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.urls import reverse
import requests
from courses.models import Course
from .models import Purchase
from core.utils import send_templated_email
from django.contrib.sites.shortcuts import get_current_site


@login_required
def initiate_payment(request, course_slug):
    """Initiate Paystack payment for a course"""
    course = get_object_or_404(Course, slug=course_slug, is_published=True)
    
    # Check if course is free
    if course.is_free:
        messages.info(request, 'This course is free. You can start learning immediately.')
        return redirect('courses:course_detail', slug=course_slug)
    
    # Check if user already purchased
    existing_purchase = Purchase.objects.filter(
        user=request.user,
        course=course,
        status='completed'
    ).first()
    
    if existing_purchase:
        messages.info(request, 'You already have access to this course.')
        return redirect('courses:course_detail', slug=course_slug)
    
    # Create purchase record
    purchase = Purchase.objects.create(
        user=request.user,
        course=course,
        amount=course.price,
        status='pending'
    )
    
    paystack_secret_key = settings.PAYSTACK_SECRET_KEY
    
    if not paystack_secret_key:
        messages.error(request, 'Payment system is not configured. Please add PAYSTACK_SECRET_KEY to your .env file.')
        purchase.delete()
        return redirect('courses:course_detail', slug=course_slug)
    
    # Convert amount to kobo (Paystack uses kobo)
    amount_in_kobo = int(float(course.price) * 100)
    
    # Prepare callback URL
    callback_url = request.build_absolute_uri(
        reverse('payments:verify_payment', kwargs={'purchase_id': purchase.id})
    )
    
    # Initialize Paystack transaction
    url = "https://api.paystack.co/transaction/initialize"
    headers = {
        "Authorization": f"Bearer {paystack_secret_key}",
        "Content-Type": "application/json"
    }
    data = {
        "email": request.user.email,
        "amount": amount_in_kobo,
        "reference": purchase.reference,
        "callback_url": callback_url,
        "metadata": {
            "course_title": course.title,
            "user_id": request.user.id,
            "purchase_id": str(purchase.id)
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=10)
        response_data = response.json()
        
        if response_data.get('status'):
            # Save Paystack reference
            purchase.paystack_reference = response_data['data']['reference']
            purchase.save()
            
            # Redirect to Paystack payment page
            authorization_url = response_data['data']['authorization_url']
            return redirect(authorization_url)
        else:
            error_message = response_data.get('message', 'Unknown error from payment provider')
            messages.error(request, f'Payment initialization failed: {error_message}')
            
            if settings.DEBUG:
                print(f"[v0] Paystack Error Response: {response_data}")
            
            purchase.status = 'failed'
            purchase.save()
            return redirect('courses:course_detail', slug=course_slug)
    
    except requests.exceptions.Timeout:
        messages.error(request, 'Payment service timeout. Please check your internet connection and try again.')
        purchase.status = 'failed'
        purchase.save()
        return redirect('courses:course_detail', slug=course_slug)
    
    except requests.exceptions.RequestException as e:
        messages.error(request, f'Network error: Unable to connect to payment service. Please try again.')
        if settings.DEBUG:
            print(f"[v0] Payment Request Error: {str(e)}")
        purchase.status = 'failed'
        purchase.save()
        return redirect('courses:course_detail', slug=course_slug)
    
    except Exception as e:
        messages.error(request, f'Payment error: {str(e)}')
        if settings.DEBUG:
            print(f"[v0] Payment Exception: {str(e)}")
        purchase.status = 'failed'
        purchase.save()
        return redirect('courses:course_detail', slug=course_slug)


@login_required
def verify_payment(request, purchase_id):
    """Verify Paystack payment"""
    purchase = get_object_or_404(Purchase, id=purchase_id, user=request.user)
    
    # Get reference from query params
    reference = request.GET.get('reference', purchase.paystack_reference)
    
    if not reference:
        messages.error(request, 'Invalid payment reference.')
        return redirect('payments:payment_failed', purchase_id=purchase_id)
    
    paystack_secret_key = settings.PAYSTACK_SECRET_KEY
    
    if not paystack_secret_key:
        messages.error(request, 'Payment verification failed: System not configured.')
        return redirect('payments:payment_failed', purchase_id=purchase_id)
    
    # Verify with Paystack
    url = f"https://api.paystack.co/transaction/verify/{reference}"
    headers = {
        "Authorization": f"Bearer {paystack_secret_key}",
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response_data = response.json()
        
        if response_data.get('status') and response_data['data']['status'] == 'success':
            # Payment successful
            purchase.status = 'completed'
            purchase.save()
            
            site_url = f"{request.scheme}://{get_current_site(request).domain}"
            send_templated_email(
                subject=f'Course Purchase Confirmed - {purchase.course.title}',
                template_name='emails/course_purchase.html',
                context={
                    'user': request.user,
                    'course': purchase.course,
                    'purchase': purchase,
                    'site_url': site_url,
                },
                recipient_list=[request.user.email],
                email_type='purchase_confirmation'
            )
            
            send_templated_email(
                subject='New Course Purchase',
                template_name='emails/admin_new_purchase.html',
                context={
                    'purchase': purchase,
                    'site_url': site_url,
                },
                recipient_list=[settings.ADMIN_EMAIL] if hasattr(settings, 'ADMIN_EMAIL') else [],
                email_type='admin_new_purchase'
            )
            
            return redirect('payments:payment_success', purchase_id=purchase_id)
        else:
            error_message = response_data.get('message', 'Payment verification failed')
            messages.error(request, error_message)
            
            if settings.DEBUG:
                print(f"[v0] Paystack Verification Error: {response_data}")
            
            purchase.status = 'failed'
            purchase.save()
            return redirect('payments:payment_failed', purchase_id=purchase_id)
    
    except Exception as e:
        messages.error(request, f'Verification error: {str(e)}')
        if settings.DEBUG:
            print(f"[v0] Verification Exception: {str(e)}")
        return redirect('payments:payment_failed', purchase_id=purchase_id)


@login_required
def payment_success(request, purchase_id):
    """Payment success page"""
    purchase = get_object_or_404(Purchase, id=purchase_id, user=request.user, status='completed')
    context = {
        'purchase': purchase,
    }
    return render(request, 'payments/success.html', context)


@login_required
def payment_failed(request, purchase_id):
    """Payment failed page"""
    purchase = get_object_or_404(Purchase, id=purchase_id, user=request.user)
    context = {
        'purchase': purchase,
    }
    return render(request, 'payments/failed.html', context)
