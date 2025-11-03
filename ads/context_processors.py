from .models import Advertisement


def global_ads(request):
    """Context processor to make ads available globally in templates"""
    return {
        'top_banner_ad': Advertisement.get_active_ad('top_banner'),
        'sidebar_ad': Advertisement.get_active_ad('sidebar'),
        'bottom_banner_ad': Advertisement.get_active_ad('bottom_banner'),
        'in_content_ad': Advertisement.get_active_ad('in_content'),
    }
