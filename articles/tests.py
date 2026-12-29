from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import User
from articles.models import Article
from publishers.models import Publisher


class ArticleWorkflowTests(TestCase):
    """Test article authoring, visibility, and approval side effects."""

    def setUp(self):
        self.writer = User.objects.create_user(
            "writer",
            password="StrongPass123!",
            email="writer@example.com",
            role=User.Role.JOURNALIST,
        )
        self.editor = User.objects.create_user(
            "editor",
            password="StrongPass123!",
            email="editor@example.com",
            role=User.Role.EDITOR,
        )
        self.reader = User.objects.create_user(
            "reader",
            password="StrongPass123!",
            email="reader@example.com",
        )
        self.publisher = Publisher.objects.create(name="City News")
        self.publisher.journalists.add(self.writer)
        self.publisher.editors.add(self.editor)
        self.article = Article.objects.create(
            title="Local development",
            content="News content",
            author=self.writer,
            publisher=self.publisher,
        )

    def test_reader_cannot_create_article(self):
        self.client.force_login(self.reader)
        response = self.client.post(
            "/articles/create/",
            {
                "title": "Not allowed",
                "content": "No",
                "publisher": self.publisher.pk,
            },
        )
        self.assertEqual(response.status_code, 403)

    def test_writer_can_submit_article(self):
        self.client.force_login(self.writer)
        response = self.client.post(
            "/articles/create/",
            {
                "title": "New story",
                "content": "A complete story",
                "publisher": self.publisher.pk,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Article.objects.filter(
                title="New story",
                author=self.writer,
            ).exists()
        )

    @patch("articles.signals.requests.post")
    def test_editor_approval_triggers_internal_api_call(self, mock_post):
        self.client.force_login(self.editor)
        response = self.client.post(f"/articles/{self.article.pk}/approve/")
        self.assertEqual(response.status_code, 302)
        self.article.refresh_from_db()
        self.assertTrue(self.article.approved)
        mock_post.assert_called_once()

    @patch("articles.signals.requests.post")
    def test_approval_sends_email_to_author_and_subscribers(self, mock_post):
        from django.core import mail

        self.reader.subscribed_publishers.add(self.publisher)
        self.client.force_login(self.editor)
        self.client.post(f"/articles/{self.article.pk}/approve/")

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("reader@example.com", mail.outbox[0].to)

    def test_editor_can_see_unapproved_articles_in_review_list(self):
        self.client.force_login(self.editor)
        response = self.client.get("/articles/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.article.title)

    def test_unapproved_article_hidden_from_reader(self):
        self.client.force_login(self.reader)
        response = self.client.get(f"/articles/{self.article.pk}/")
        self.assertEqual(response.status_code, 403)


class ArticleApiTests(TestCase):
    """Test article API authentication and role-based operations."""

    def setUp(self):
        self.writer = User.objects.create_user(
            "apiwriter",
            password="StrongPass123!",
            role=User.Role.JOURNALIST,
        )
        self.reader = User.objects.create_user(
            "apireader",
            password="StrongPass123!",
        )

        with patch("articles.signals.requests.post"):
            self.article = Article.objects.create(
                title="Approved story",
                content="Text",
                author=self.writer,
                approved=True,
            )

        self.client = APIClient()

    def test_anonymous_api_access_is_denied(self):
        response = self.client.get("/api/articles/")
        self.assertEqual(response.status_code, 401)

    def test_reader_can_list_approved_articles(self):
        self.client.force_authenticate(self.reader)
        response = self.client.get("/api/articles/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_reader_cannot_create_article(self):
        self.client.force_authenticate(self.reader)
        response = self.client.post(
            "/api/articles/",
            {
                "title": "No",
                "content": "No",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_journalist_can_create_article(self):
        self.client.force_authenticate(self.writer)
        response = self.client.post(
            "/api/articles/",
            {
                "title": "API story",
                "content": "Created through API",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["author"], "apiwriter")
