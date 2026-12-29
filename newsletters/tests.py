from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import User
from articles.models import Article
from newsletters.models import Newsletter


class NewsletterTests(TestCase):
    """Test newsletter creation and role-based API permissions."""

    def setUp(self):
        self.writer = User.objects.create_user(
            "writer",
            password="StrongPass123!",
            role=User.Role.JOURNALIST,
        )
        self.reader = User.objects.create_user(
            "reader",
            password="StrongPass123!",
        )

        # Prevent the approval signal from making a real HTTP request.
        with patch("articles.signals.requests.post"):
            self.article = Article.objects.create(
                title="Approved",
                content="Text",
                author=self.writer,
                approved=True,
            )

        self.newsletter = Newsletter.objects.create(
            title="Weekly",
            description="Weekly digest",
            author=self.writer,
        )
        self.newsletter.articles.add(self.article)

    def test_newsletter_contains_selected_articles(self):
        self.assertIn(
            self.article,
            self.newsletter.articles.all(),
        )

    def test_reader_cannot_create_newsletter(self):
        client = APIClient()
        client.force_authenticate(self.reader)

        response = client.post(
            "/api/newsletters/",
            {
                "title": "Not allowed",
                "description": "No",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_journalist_can_create_newsletter(self):
        client = APIClient()
        client.force_authenticate(self.writer)

        response = client.post(
            "/api/newsletters/",
            {
                "title": "API digest",
                "description": "A digest",
                "articles": [self.article.pk],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
