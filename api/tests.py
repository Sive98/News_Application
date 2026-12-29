from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from accounts.models import User
from api.models import ApprovedArticleLog
from articles.models import Article
from publishers.models import Publisher


class SubscriptionApiTests(TestCase):
    """Verify that readers receive only articles from their subscriptions."""

    def setUp(self):
        self.reader = User.objects.create_user(
            "reader", password="StrongPass123!"
        )
        self.writer_one = User.objects.create_user(
            "writer1", password="StrongPass123!", role=User.Role.JOURNALIST
        )
        self.writer_two = User.objects.create_user(
            "writer2", password="StrongPass123!", role=User.Role.JOURNALIST
        )
        self.publisher = Publisher.objects.create(name="Subscribed Times")
        self.other_publisher = Publisher.objects.create(name="Other Times")
        self.reader.subscribed_publishers.add(self.publisher)
        self.reader.subscribed_journalists.add(self.writer_two)

        with patch("articles.signals.requests.post"):
            self.subscribed_article = Article.objects.create(
                title="Publisher story",
                content="Content",
                author=self.writer_one,
                publisher=self.publisher,
                approved=True,
            )
            self.journalist_story = Article.objects.create(
                title="Journalist story",
                content="Content",
                author=self.writer_two,
                approved=True,
            )
            self.other_story = Article.objects.create(
                title="Unsubscribed story",
                content="Content",
                author=self.writer_one,
                publisher=self.other_publisher,
                approved=True,
            )
            self.draft = Article.objects.create(
                title="Draft story",
                content="Content",
                author=self.writer_two,
                approved=False,
            )

        self.client = APIClient()
        self.client.force_authenticate(self.reader)

    def test_reader_receives_only_subscribed_approved_articles(self):
        response = self.client.get("/api/articles/subscribed/")
        self.assertEqual(response.status_code, 200)
        titles = {item["title"] for item in response.data["results"]}
        self.assertEqual(titles, {"Publisher story", "Journalist story"})

    def test_non_reader_cannot_use_subscription_endpoint(self):
        journalist = self.writer_one
        self.client.force_authenticate(journalist)
        response = self.client.get("/api/articles/subscribed/")
        self.assertEqual(response.status_code, 403)


class ApprovalLogApiTests(TestCase):
    """Test the internal endpoint that records approved article events."""

    def setUp(self):
        self.editor = User.objects.create_user(
            "editor", password="StrongPass123!", role=User.Role.EDITOR
        )
        self.writer = User.objects.create_user(
            "writer", password="StrongPass123!", role=User.Role.JOURNALIST
        )

        with patch("articles.signals.requests.post"):
            self.article = Article.objects.create(
                title="Approved",
                content="Text",
                author=self.writer,
                approved=True,
            )

        self.client = APIClient()
        self.client.force_authenticate(self.editor)

    @override_settings(INTERNAL_API_SECRET="test-secret")
    def test_valid_internal_secret_logs_article(self):
        response = self.client.post(
            "/api/approved/",
            {"article_id": self.article.pk},
            format="json",
            HTTP_X_INTERNAL_SECRET="test-secret",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            ApprovedArticleLog.objects.filter(article=self.article).exists()
        )

    @override_settings(INTERNAL_API_SECRET="test-secret")
    def test_invalid_internal_secret_is_rejected(self):
        response = self.client.post(
            "/api/approved/",
            {"article_id": self.article.pk},
            format="json",
            HTTP_X_INTERNAL_SECRET="wrong",
        )
        self.assertEqual(response.status_code, 403)
