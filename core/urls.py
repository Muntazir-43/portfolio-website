from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.views.static import serve
from django.http import HttpResponse
from portfolio.sitemaps import StaticViewSitemap, ProjectSitemap, BlogSitemap
from portfolio.models import Project, BlogPost

sitemaps = {
    'static': StaticViewSitemap,
    'projects': ProjectSitemap,
    'blog': BlogSitemap,
}


def robots_txt(request):
    sitemap_url = request.build_absolute_uri('/sitemap.xml')
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /ckeditor5/",
        "Disallow: /testimonial/",
        "",
        f"Sitemap: {sitemap_url}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def llms_txt(request):
    base = "https://muntazirmehdi.site"
    projects = Project.objects.select_related('category').order_by('-is_featured', '-created_at')
    posts = BlogPost.objects.select_related('category').order_by('-publish_date')

    lines = [
        "# Muntazir Mehdi",
        "",
        "> Official portfolio and technical blog of Muntazir Mehdi, a Full-Stack Python & GenAI Developer based in Islamabad, Pakistan.",
        "",
        "Muntazir Mehdi builds scalable web applications, REST APIs, intelligent chatbots, Retrieval-Augmented Generation (RAG) systems, and AI agents using Python, Django, FastAPI, Node.js, and Generative AI technologies.",
        "",
        "## Official Identity & Profiles",
        f"- Official Website: {base}/",
        f"- About Page: {base}/about/",
        "- Location: Islamabad, Pakistan",
        "- Education: BS in Software Engineering, University of Azad Jammu & Kashmir, Muzaffarabad (2022–2026)",
        "- Email: muntazir.mehdi.baltistani@gmail.com",
        "- GitHub: https://github.com/Muntazir-43",
        "- LinkedIn: https://www.linkedin.com/in/-muntazir-mehdi",
        "- X (Twitter): https://x.com/engr_muntazir_",
        "",
        "## Core Technical Skills",
        "- Python & Backend Development: Python, Django, FastAPI, Node.js, REST APIs",
        "- Frontend Development: HTML, CSS, JavaScript, Responsive UI",
        "- Generative AI & AI Engineering: LLMs, Prompt Engineering, AI Chatbots, RAG, AI Agents",
        "- Machine Learning & Deep Learning: Scikit-learn, TensorFlow, PyTorch, Model Evaluation",
        "- Databases & Development Tools: MySQL, MongoDB, Firebase, Git, GitHub",
        "",
        "## Key Pages",
        f"- [Home]({base}/): Overview of services, skills, featured projects, and contact links.",
        f"- [About Me]({base}/about/): Education, technical skills, academic and professional highlights.",
        f"- [Portfolio]({base}/portfolio/): Selected full-stack web, AI chatbot, and mobile engineering projects.",
        f"- [Blog]({base}/blog/): Technical articles on Python, web development, RAG, and AI agents.",
        f"- [FAQ]({base}/faq/): Common questions about technologies, availability, timelines, and AI integration.",
        f"- [Contact]({base}/contact/): Inquiry form and direct email for freelance projects and collaborations.",
        "",
        "## Projects",
    ]

    for p in projects:
        desc = p.tagline or (p.category.name if p.category else "Software project")
        stack_note = f" (Stack: {p.stack})" if p.stack else ""
        lines.append(f"- [{p.title}]({base}{p.get_absolute_url()}): {desc}{stack_note}")

    lines.extend(["", "## Technical Articles"])
    for post in posts:
        cat = f" [{post.category.name}]" if post.category else ""
        lines.append(f"- [{post.title}]({base}{post.get_absolute_url()}): Published {post.publish_date.isoformat()} by {post.author}.{cat}")

    lines.extend([
        "",
        "## Sitemap & Crawling",
        f"- Sitemap: {base}/sitemap.xml",
        f"- Robots: {base}/robots.txt",
    ])
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('portfolio.urls')),
    path("ckeditor5/", include('django_ckeditor_5.urls')),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('llms.txt', llms_txt, name='llms_txt'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
else:
    # Serve media files in production on hosting platforms with local storage
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]

handler404 = 'portfolio.views.handler404'
