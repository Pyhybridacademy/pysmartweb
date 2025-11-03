from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileUpdateForm
from payments.models import Purchase
from django.db.models import Count, Sum
from core.utils import send_templated_email, send_admin_notification
from django.contrib.sites.shortcuts import get_current_site
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from payments.models import Purchase
from template.models import TemplatePurchase


def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            
            site_url = f"{request.scheme}://{get_current_site(request).domain}"
            send_templated_email(
                subject='Welcome to PySmartAcademy!',
                template_name='emails/welcome.html',
                context={
                    'user': user,
                    'site_url': site_url,
                },
                recipient_list=[user.email],
                email_type='welcome'
            )
            
            send_templated_email(
                subject='New User Registration',
                template_name='emails/admin_new_user.html',
                context={
                    'user': user,
                    'site_url': site_url,
                },
                recipient_list=[settings.ADMIN_EMAIL] if hasattr(settings, 'ADMIN_EMAIL') else [],
                email_type='admin_new_user'
            )
            
            messages.success(request, f'Account created successfully for {username}! You can now log in.')
            return redirect('accounts:login')
    else:
        form = RegisterForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                next_url = request.GET.get('next', 'accounts:dashboard')
                return redirect(next_url)
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def dashboard(request):
    purchases = Purchase.objects.filter(user=request.user).select_related('course')
    template_purchases = TemplatePurchase.objects.filter(user=request.user).select_related('template')
    
    total_courses = purchases.count()
    total_spent = sum(purchase.amount for purchase in purchases)
    
    total_templates = template_purchases.count()
    total_template_spent = sum(purchase.amount for purchase in template_purchases)
    
    recent_purchases = purchases.order_by('-created_at')[:5]
    recent_template_purchases = template_purchases.order_by('-created_at')[:5]
    
    context = {
        'purchases': purchases,
        'template_purchases': template_purchases,
        'total_courses': total_courses,
        'total_templates': total_templates,
        'total_spent': total_spent + total_template_spent,
        'recent_purchases': recent_purchases,
        'recent_template_purchases': recent_template_purchases,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile(request):
    """User profile view and update"""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user.profile)
    
    return render(request, 'accounts/profile.html', {'form': form})
