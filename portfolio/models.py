import math
from django.db import models
from django.urls import reverse
from django.utils.html import strip_tags
from django_ckeditor_5.fields import CKEditor5Field

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

class Project(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='projects')
    thumbnail = models.ImageField(upload_to='projects/')
    tagline = models.CharField(max_length=300, blank=True, help_text="A short, catchy hook for the project.")
    
    # Structured Description Fields
    overview = CKEditor5Field('Overview', config_name='extends', blank=True, null=True)
    problem_statement = CKEditor5Field('Problem Statement', config_name='extends', blank=True, null=True)
    solution = CKEditor5Field('Solution', config_name='extends', blank=True, null=True)
    key_features = CKEditor5Field('Key Features', config_name='extends', blank=True, null=True)
    challenges_solutions = CKEditor5Field('Challenges & Solutions', config_name='extends', blank=True, null=True)
    my_contribution = CKEditor5Field('My Contribution', config_name='extends', blank=True, null=True)
    results = CKEditor5Field('Results', config_name='extends', blank=True, null=True)
    future_improvements = CKEditor5Field('Future Improvements', config_name='extends', blank=True, null=True)

    stack = models.CharField(max_length=200, help_text="Django, Flutter, AI, etc.")
    client = models.CharField(max_length=200, blank=True)
    project_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_featured = models.BooleanField(default=False)
    featured_summary = models.TextField(blank=True, help_text="Summary displayed only if this project is featured.")

    @property
    def stack_list(self):
        if not self.stack:
            return []
        return [s.strip() for s in self.stack.split(',') if s.strip()]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('portfolio_details', kwargs={'slug': self.slug})
    
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.is_featured:
            if not self.featured_summary:
                raise ValidationError({"featured_summary": "Featured summary is required when this item is featured."})
            
            qs = Project.objects.filter(is_featured=True)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError("Another project is already featured. Unfeature it first.")

class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    author = models.CharField(max_length=100, default="Muntazir Mehdi")
    thumbnail = models.ImageField(upload_to='blog/')
    featured_summary = models.TextField(help_text="A summary for the blog. Only visible in admin if featured.", max_length=500, blank=True)
    content = CKEditor5Field('Content', config_name='extends')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='blog_posts')
    publish_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_featured = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog_post', kwargs={'slug': self.slug})
    
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.is_featured:
            if not self.featured_summary:
                raise ValidationError({"featured_summary": "Featured summary is required when this item is featured."})
            
            qs = BlogPost.objects.filter(is_featured=True)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError("Another blog post is already featured. Unfeature it first.")

    @property
    def automated_read_time(self):
        """Calculates read time based on word count (approx 200 words per minute)."""
        html_content = self.content
        plain_text = strip_tags(html_content)
        word_count = len(plain_text.split())
        read_time_min = math.ceil(word_count / 200)
        return read_time_min if read_time_min > 0 else 1

class Comment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    admin_reply = models.TextField(blank=True, null=True, help_text="Official reply from the author.")

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Comment by {self.name} on {self.post.title}"

class ContactMessage(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    budget_range = models.CharField(max_length=50, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Message from {self.first_name} {self.last_name} - {self.email}"
