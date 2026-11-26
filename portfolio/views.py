import math
from django.shortcuts import render, get_object_or_404, redirect
from .models import Project, BlogPost, Category, ContactMessage
from .forms import ContactForm, CommentForm
from django.db.models import Q
from django.contrib import messages
from django.core.mail import EmailMessage
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def get_paginated_data(queryset, page, first_page_size=4, other_page_size=8):
    total = queryset.count()
    try:
        page = int(page) if page else 1
    except ValueError:
        page = 1
    
    if page == 1:
        start = 0
        end = first_page_size
    else:
        start = first_page_size + (page - 2) * other_page_size
        end = start + other_page_size
    
    items = queryset[start:end]
    
    # Calculate total pages
    if total <= first_page_size:
        total_pages = 1
    else:
        total_pages = 1 + math.ceil((total - first_page_size) / other_page_size)
    
    has_next = page < total_pages
    has_previous = page > 1
    
    return items, {
        'current_page': page,
        'has_next': has_next,
        'has_previous': has_previous,
        'total_pages': total_pages,
        'page_range': range(1, total_pages + 1),
        'next_page_number': page + 1 if has_next else None,
        'previous_page_number': page - 1 if has_previous else None,
    }

def home(request):
    # Latest three projects (featured ones first)
    featured_projects = Project.objects.all().order_by('-is_featured', '-created_at')[:3]
    latest_posts = BlogPost.objects.order_by('-publish_date')[:4]
    return render(request, 'index.html', {
        'featured_projects': featured_projects,
        'latest_posts': latest_posts
    })

def about(request):
    return render(request, 'about.html')

def portfolio(request):
    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    page = request.GET.get('page', 1)
    
    projects = Project.objects.all().order_by('-created_at')
    
    if category_slug:
        projects = projects.filter(category__slug=category_slug)
        
    if query:
        projects = projects.filter(
            Q(title__icontains=query) | 
            Q(tagline__icontains=query) | 
            Q(stack__icontains=query)
        )
        
    categories = Category.objects.all()
    featured_project = Project.objects.filter(is_featured=True).first()
    
    paginated_projects, pagination = get_paginated_data(projects, page)
    
    context = {
        'projects': paginated_projects,
        'categories': categories,
        'featured_project': featured_project,
        'pagination': pagination,
        'category_slug': category_slug,
        'query': query
    }

    if request.headers.get('HX-Request'):
        return render(request, 'partials/portfolio_list.html', context)
        
    return render(request, 'portfolio.html', context)

def portfolio_details(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, 'portfolio-details.html', {'project': project})

def faq(request):
    return render(request, 'faq.html')

def blog(request):
    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    page = request.GET.get('page', 1)
    
    posts = BlogPost.objects.all().order_by('-publish_date')
    
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
        
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | 
            Q(content__icontains=query)
        )
        
    categories = Category.objects.all()
    featured_post = BlogPost.objects.filter(is_featured=True).first()
    
    paginated_posts, pagination = get_paginated_data(posts, page)
    
    context = {
        'posts': paginated_posts,
        'categories': categories,
        'featured_post': featured_post,
        'pagination': pagination,
        'category_slug': category_slug,
        'query': query
    }

    if request.headers.get('HX-Request'):
        return render(request, 'partials/blog_list.html', context)
    
    return render(request, 'blog.html', context)

def blog_details(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    comments = post.comments.filter(is_approved=True)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.post = post
            new_comment.save()
            
            if request.headers.get('HX-Request'):
                return render(request, 'partials/comment_success.html')
            
            return redirect('blog_post', slug=post.slug)
    else:
        form = CommentForm()
        
    return render(request, 'blog-details.html', {
        'post': post,
        'comments': comments,
        'form': form
    })

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_msg = form.save()
            
            # Send email only if SMTP credentials are provided
            if settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD:
                subject = f"New Portfolio Inquiry from {contact_msg.first_name}"
                message_body = f"Name: {contact_msg.first_name} {contact_msg.last_name}\n" \
                               f"Email: {contact_msg.email}\n" \
                               f"Budget: {contact_msg.budget_range}\n\n" \
                               f"Message:\n{contact_msg.message}"
                try:
                    EmailMessage(
                        subject,
                        message_body,
                        settings.DEFAULT_FROM_EMAIL,
                        [admin[1] for admin in settings.ADMINS],
                        reply_to=[contact_msg.email],
                    ).send(fail_silently=True)
                except Exception:
                    logger.exception("Failed to send contact notification email")

            messages.success(request, "Your message has been sent successfully! I'll get back to you soon.")
            
            if request.headers.get('HX-Request'):
                return render(request, 'partials/contact_success.html')
                
            return redirect('contact')
        else:
            if request.headers.get('HX-Request'):
                return render(request, 'partials/contact_form.html', {'form': form})
    else:
        form = ContactForm()
    
    return render(request, 'contact.html', {'form': form})

def testimonial(request):
    return render(request, 'testimonial.html')

def handler404(request, exception):
    return render(request, '404.html', status=404)
