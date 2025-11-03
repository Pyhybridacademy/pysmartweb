from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.contrib.sites.shortcuts import get_current_site
from django.conf import settings
import requests
from .models import Template, TemplatePurchase
from core.utils import send_templated_email


def template_list(request):
    """Display all published templates"""
    templates = Template.objects.filter(is_published=True)
    
    for template in templates:
        if template.tech_stack:
            template.tech_stack_list = [tech.strip() for tech in template.tech_stack.split(',')]
        else:
            template.tech_stack_list = []
    
    context = {
        'templates': templates,
    }
    return render(request, 'template/template_list.html', context)


def template_detail(request, slug):
    """Display template details"""
    template = get_object_or_404(Template, slug=slug, is_published=True)
    
    if template.tech_stack:
        template.tech_stack_list = [tech.strip() for tech in template.tech_stack.split(',')]
    else:
        template.tech_stack_list = []
    
    # Check if user has access
    has_access = False
    if request.user.is_authenticated:
        has_access = template.user_has_access(request.user)
    
    context = {
        'template': template,
        'has_access': has_access,
    }
    return render(request, 'template/template_detail.html', context)


@login_required
def initiate_payment(request, template_slug):
    """Initiate Paystack payment for a template"""
    template = get_object_or_404(Template, slug=template_slug, is_published=True)
    
    # Check if template is free
    if template.is_free:
        messages.info(request, 'This template is free. You can download it immediately.')
        return redirect('template:template_detail', slug=template_slug)
    
    # Check if user already purchased
    existing_purchase = TemplatePurchase.objects.filter(
        user=request.user,
        template=template,
        status='completed'
    ).first()
    
    if existing_purchase:
        messages.info(request, 'You already have access to this template.')
        return redirect('template:template_detail', slug=template_slug)
    
    # Create purchase record
    purchase = TemplatePurchase.objects.create(
        user=request.user,
        template=template,
        amount=template.price,
        status='pending'
    )
    
    paystack_secret_key = settings.PAYSTACK_SECRET_KEY
    
    if not paystack_secret_key:
        messages.error(request, 'Payment system is not configured. Please add PAYSTACK_SECRET_KEY to your .env file.')
        purchase.delete()
        return redirect('template:template_detail', slug=template_slug)
    
    # Convert amount to kobo (Paystack uses kobo)
    amount_in_kobo = int(float(template.price) * 100)
    
    # Prepare callback URL
    callback_url = request.build_absolute_uri(
        reverse('template:verify_payment', kwargs={'purchase_id': purchase.id})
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
            "template_title": template.title,
            "user_id": request.user.id,
            "purchase_id": str(purchase.id)
        }
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=10)
        response_data = response.json()
        
        if response_data.get('status'):
            # Redirect to Paystack payment page
            authorization_url = response_data['data']['authorization_url']
            return redirect(authorization_url)
        else:
            error_message = response_data.get('message', 'Unknown error from payment provider')
            messages.error(request, f'Payment initialization failed: {error_message}')
            purchase.status = 'failed'
            purchase.save()
            return redirect('template:template_detail', slug=template_slug)
    
    except Exception as e:
        messages.error(request, f'Payment error: {str(e)}')
        purchase.status = 'failed'
        purchase.save()
        return redirect('template:template_detail', slug=template_slug)


@login_required
def verify_payment(request, purchase_id):
    """Verify Paystack payment"""
    purchase = get_object_or_404(TemplatePurchase, id=purchase_id, user=request.user)
    
    # Get reference from query params
    reference = request.GET.get('reference', purchase.reference)
    
    if not reference:
        messages.error(request, 'Invalid payment reference.')
        return redirect('template:payment_failed', purchase_id=purchase_id)
    
    paystack_secret_key = settings.PAYSTACK_SECRET_KEY
    
    if not paystack_secret_key:
        messages.error(request, 'Payment verification failed: System not configured.')
        return redirect('template:payment_failed', purchase_id=purchase_id)
    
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
            
            # Send confirmation email
            site_url = f"{request.scheme}://{get_current_site(request).domain}"
            send_templated_email(
                subject=f'Template Purchase Confirmed - {purchase.template.title}',
                template_name='emails/template_purchase.html',
                context={
                    'user': request.user,
                    'template': purchase.template,
                    'purchase': purchase,
                    'site_url': site_url,
                },
                recipient_list=[request.user.email],
                email_type='purchase_confirmation'
            )
            
            return redirect('template:payment_success', purchase_id=purchase_id)
        else:
            purchase.status = 'failed'
            purchase.save()
            return redirect('template:payment_failed', purchase_id=purchase_id)
    
    except Exception as e:
        messages.error(request, f'Verification error: {str(e)}')
        return redirect('template:payment_failed', purchase_id=purchase_id)


@login_required
def payment_success(request, purchase_id):
    """Payment success page"""
    purchase = get_object_or_404(TemplatePurchase, id=purchase_id, user=request.user, status='completed')
    context = {
        'purchase': purchase,
    }
    return render(request, 'template/payment_success.html', context)


@login_required
def payment_failed(request, purchase_id):
    """Payment failed page"""
    purchase = get_object_or_404(TemplatePurchase, id=purchase_id, user=request.user)
    context = {
        'purchase': purchase,
    }
    return render(request, 'template/payment_failed.html', context)
