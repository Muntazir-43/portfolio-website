from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from .models import Category, Project, BlogPost, ContactMessage, Comment

@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    list_display = ('name', 'slug')

@admin.register(Project)
class ProjectAdmin(ModelAdmin):
    prepopulated_fields = {'slug': ('title',)}
    list_display = ('title', 'category', 'is_featured', 'created_at')
    list_filter = ('category', 'is_featured')
    search_fields = ('title', 'overview', 'stack')

    fieldsets = (
        ("Basic Information", {
            "fields": ("title", "slug", "tagline", "category", "thumbnail", "client", "project_url"),
        }),
        ("Project Details", {
            "fields": (
                "overview", 
                "problem_statement", 
                "solution", 
                "key_features", 
                "stack", 
                "challenges_solutions", 
                "my_contribution", 
                "results", 
                "future_improvements"
            ),
        }),
        ("Featured Settings", {
            "fields": ("is_featured", "featured_summary"),
        }),
    )

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        
        another_featured = Project.objects.filter(is_featured=True)
        if obj:
            another_featured = another_featured.exclude(pk=obj.pk)
        
        if another_featured.exists():
            # Remove Featured Settings if another project is already featured
            fieldsets = [fs for fs in fieldsets if fs[0] != "Featured Settings"]
        return fieldsets

    class Media:
        js = ('assets/js/admin_featured.js',)

@admin.register(BlogPost)
class BlogPostAdmin(ModelAdmin):
    prepopulated_fields = {'slug': ('title',)}
    list_display = ('title', 'category', 'publish_date', 'is_featured', 'author')
    list_filter = ('category', 'publish_date', 'is_featured')
    search_fields = ('title', 'content')

    def get_fields(self, request, obj=None):
        fields = ['title', 'slug', 'author', 'thumbnail', 'category', 'publish_date', 'content', 'is_featured', 'featured_summary']
        
        another_featured = BlogPost.objects.filter(is_featured=True)
        if obj:
            another_featured = another_featured.exclude(pk=obj.pk)
        
        if another_featured.exists():
            fields = [f for f in fields if f not in ['is_featured', 'featured_summary']]
        return fields

    class Media:
        js = ('assets/js/admin_featured.js',)

@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'budget_range', 'created_at', 'status_tag')
    list_filter = ('is_read', 'created_at')
    readonly_fields = ('first_name', 'last_name', 'email', 'budget_range', 'message', 'created_at')
    
    def status_tag(self, obj):
        if not obj.is_read:
            return format_html(
                '<span class="bg-primary-600 text-white px-2 py-0.5 rounded text-xs font-semibold uppercase">{}</span>',
                "New"
            )
        return format_html(
            '<span class="bg-gray-200 text-gray-600 px-2 py-0.5 rounded text-xs font-semibold uppercase">{}</span>',
            "Read"
        )
    status_tag.short_description = "Status"

    def change_view(self, request, object_id, form_url='', extra_context=None):
        # Automatically mark message as read when opened
        obj = self.get_object(request, object_id)
        if obj and not obj.is_read:
            obj.is_read = True
            obj.save()
        return super().change_view(request, object_id, form_url, extra_context)

@admin.register(Comment)
class CommentAdmin(ModelAdmin):
    list_display = ('name', 'post', 'created_at', 'approval_status')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('name', 'email', 'message')
    actions = ['approve_comments']
    fields = ('post', 'name', 'email', 'message', 'is_approved', 'admin_reply')

    def approval_status(self, obj):
        if not obj.is_approved:
            return format_html(
                '<span class="bg-red-600 text-white px-2 py-0.5 rounded text-xs font-semibold uppercase">{}</span>',
                "Pending"
            )
        return format_html(
            '<span class="bg-green-600 text-white px-2 py-0.5 rounded text-xs font-semibold uppercase">{}</span>',
            "Approved"
        )
    approval_status.short_description = "Status"

    @admin.action(description="Approve selected comments")
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)
