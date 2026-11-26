from django.test import TestCase, Client
from django.urls import reverse
from .models import Category, BlogPost, Project, ContactMessage, Comment

class PortfolioTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Web Development", slug="web-dev")
        self.post = BlogPost.objects.create(
            title="Test Post",
            slug="test-post",
            content="<p>Test content</p>",
            category=self.category,
            publish_date="2026-05-27"
        )
        self.project = Project.objects.create(
            title="Test Project",
            slug="test-project",
            category=self.category,
            tagline="A test project",
            stack="Django"
        )

    def test_model_absolute_urls(self):
        """Test that get_absolute_url works for posts and projects."""
        self.assertEqual(self.post.get_absolute_url(), reverse('blog_post', kwargs={'slug': 'test-post'}))
        self.assertEqual(self.project.get_absolute_url(), reverse('portfolio_details', kwargs={'slug': 'test-project'}))

    def test_contact_form_submission(self):
        """Test that a valid contact form submission creates a ContactMessage."""
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john@example.com',
            'budget_range': '200-500',
            'message': 'Hello, I want to hire you.'
        }
        response = self.client.post(reverse('contact'), data)
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertEqual(ContactMessage.objects.count(), 1)
        msg = ContactMessage.objects.first()
        self.assertEqual(msg.first_name, 'John')

    def test_comment_submission_and_moderation(self):
        """Test that comments are saved but not visible until approved."""
        url = reverse('blog_post', kwargs={'slug': 'test-post'})
        data = {
            'name': 'Commenter',
            'email': 'comment@example.com',
            'message': 'Nice post!'
        }
        self.client.post(url, data)
        
        # Check database
        self.assertEqual(Comment.objects.count(), 1)
        comment = Comment.objects.first()
        self.assertFalse(comment.is_approved)

        # Check visibility on page
        response = self.client.get(url)
        self.assertNotContains(response, 'Nice post!')

        # Approve and check visibility
        comment.is_approved = True
        comment.save()
        response = self.client.get(url)
        self.assertContains(response, 'Nice post!')

    def test_admin_reply_visibility(self):
        """Test that admin replies are displayed on the blog page."""
        comment = Comment.objects.create(
            post=self.post,
            name="User",
            email="user@test.com",
            message="Initial comment",
            is_approved=True,
            admin_reply="Thank you for commenting!"
        )
        url = reverse('blog_post', kwargs={'slug': 'test-post'})
        response = self.client.get(url)
        self.assertContains(response, "Thank you for commenting!")
        self.assertContains(response, "Author") # Check for the badge
