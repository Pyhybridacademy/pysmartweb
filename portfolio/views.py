# portfolio/views.py
from django.shortcuts import render, get_object_or_404
from .models import Portfolio

def portfolio_list(request):
    """Display all published portfolio items"""
    portfolios = Portfolio.objects.filter(is_published=True)
    
    # Process tags for each portfolio item
    for portfolio in portfolios:
        portfolio.tags_list = portfolio.get_tags_list()
    
    context = {
        'portfolios': portfolios,
    }
    return render(request, 'portfolio/portfolio_list.html', context)

def portfolio_detail(request, slug):
    """Display portfolio item details"""
    portfolio = get_object_or_404(Portfolio, slug=slug, is_published=True)
    
    # Get additional images and tags
    additional_images = portfolio.get_additional_images()
    tags_list = portfolio.get_tags_list()
    
    context = {
        'portfolio': portfolio,
        'additional_images': additional_images,
        'tags_list': tags_list,
    }
    return render(request, 'portfolio/portfolio_detail.html', context)