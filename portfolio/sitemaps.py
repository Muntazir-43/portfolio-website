from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Project, BlogPost


class StaticViewSitemap(Sitemap):
    protocol = 'https'

    def items(self):
        return ['home', 'about', 'portfolio', 'blog', 'faq', 'contact']

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        priorities = {
            'home': 1.0,
            'about': 0.9,
            'portfolio': 0.8,
            'blog': 0.8,
            'faq': 0.6,
            'contact': 0.6,
        }
        return priorities.get(item, 0.5)

    def changefreq(self, item):
        if item in ('home', 'blog', 'portfolio'):
            return 'weekly'
        return 'monthly'


class ProjectSitemap(Sitemap):
    protocol = 'https'
    changefreq = 'monthly'
    priority = 0.8

    def items(self):
        return Project.objects.all().order_by('-created_at')

    def lastmod(self, obj):
        return obj.created_at


class BlogSitemap(Sitemap):
    protocol = 'https'
    changefreq = 'weekly'
    priority = 0.7

    def items(self):
        return BlogPost.objects.all().order_by('-publish_date')

    def lastmod(self, obj):
        return obj.publish_date
