from django.core.mail import send_mail
from django.conf import settings
from django.core.cache import cache
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import hashlib
import logging

logger = logging.getLogger(__name__)


def get_email_rate_limit_key(user_email):
    """Generate cache key for email rate limiting"""
    return f"email_rate_limit:{user_email}"


def get_email_cooldown_key(user_email, email_type):
    """Generate cache key for email cooldown"""
    content_hash = hashlib.md5(f"{user_email}:{email_type}".encode()).hexdigest()
    return f"email_cooldown:{content_hash}"


def can_send_email(user_email, email_type='general'):
    """
    Check if email can be sent based on rate limiting and cooldown.
    Prevents spam by limiting emails per user.
    """
    # Check rate limit (max emails per hour)
    rate_limit_key = get_email_rate_limit_key(user_email)
    email_count = cache.get(rate_limit_key, 0)
    
    if email_count >= settings.EMAIL_RATE_LIMIT:
        logger.warning(f"Rate limit exceeded for {user_email}")
        return False
    
    # Check cooldown (prevent duplicate emails)
    cooldown_key = get_email_cooldown_key(user_email, email_type)
    if cache.get(cooldown_key):
        logger.warning(f"Cooldown active for {user_email} - {email_type}")
        return False
    
    return True


def send_templated_email(subject, template_name, context, recipient_list, email_type='general'):
    """
    Send email using HTML template with spam prevention.
    Returns True if email was sent successfully.
    """
    if not recipient_list:
        return False
    
    # Check rate limiting for first recipient
    primary_recipient = recipient_list[0]
    if not can_send_email(primary_recipient, email_type):
        logger.warning(f"Email blocked by rate limiting: {email_type} to {primary_recipient}")
        return False
    
    try:
        # Render HTML email
        html_message = render_to_string(template_name, context)
        plain_message = strip_tags(html_message)
        
        # Send email
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            html_message=html_message,
            fail_silently=False,
        )
        
        # Update rate limit counter
        rate_limit_key = get_email_rate_limit_key(primary_recipient)
        email_count = cache.get(rate_limit_key, 0)
        cache.set(rate_limit_key, email_count + 1, 3600)  # 1 hour
        
        # Set cooldown
        cooldown_key = get_email_cooldown_key(primary_recipient, email_type)
        cache.set(cooldown_key, True, settings.EMAIL_COOLDOWN)
        
        logger.info(f"Email sent successfully: {email_type} to {primary_recipient}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        return False


def send_admin_notification(subject, message, html_message=None):
    """Send notification email to admin"""
    try:
        send_mail(
            subject=f"[PySmartAcademy Admin] {subject}",
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.ADMIN_EMAIL],
            html_message=html_message,
            fail_silently=True,
        )
        logger.info(f"Admin notification sent: {subject}")
    except Exception as e:
        logger.error(f"Failed to send admin notification: {str(e)}")
