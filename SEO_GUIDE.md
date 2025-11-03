# SEO Implementation Guide for PySmartAcademy

## Overview
PySmartAcademy now includes comprehensive SEO features to improve search engine visibility and rankings.

## Features Implemented

### 1. Meta Tags
All pages include:
- **Title tags** - Unique, descriptive titles for each page
- **Meta descriptions** - Compelling descriptions (150-160 characters)
- **Meta keywords** - Relevant keywords for each page
- **Canonical URLs** - Prevent duplicate content issues
- **Robots meta** - Control search engine indexing

### 2. Open Graph Tags
Social media optimization with:
- og:title, og:description, og:image
- og:type (website for static pages, article for courses)
- og:url for proper link sharing
- Optimized for Facebook, LinkedIn, and other platforms

### 3. Twitter Cards
Enhanced Twitter sharing with:
- twitter:card (summary_large_image)
- twitter:title, twitter:description, twitter:image
- Rich preview when shared on Twitter

### 4. Structured Data (JSON-LD)
Schema.org markup for:
- **Organization** - PySmartAcademy business information
- **Course** - Individual course details with pricing
- **Educational content** - Helps Google understand your content
- Rich snippets in search results

### 5. Sitemap (sitemap.xml)
Automatically generated XML sitemap including:
- All static pages (home, about, courses list)
- All published courses
- Update frequency and priority settings
- Accessible at: `https://yourdomain.com/sitemap.xml`

### 6. Robots.txt
Search engine crawler instructions:
- Allow indexing of public pages
- Block admin, login, and payment pages
- Sitemap location reference
- Accessible at: `https://yourdomain.com/robots.txt`

## How to Use

### Customizing Page SEO
Each template can override SEO blocks:

```django
{% block title %}Your Custom Title{% endblock %}
{% block description %}Your custom description here{% endblock %}
{% block keywords %}keyword1, keyword2, keyword3{% endblock %}
