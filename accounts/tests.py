from django.test import TestCase

from accounts.models import User
from publishers.models import Publisher


class UserRoleTests(TestCase):
    """Test custom user role and group assignment."""

    def test_user_is_assigned_matching_group(self):
        user = User.objects.create_user(
            "writer", password="StrongPass123!", role=User.Role.JOURNALIST
        )
        self.assertTrue(user.groups.filter(name="Journalist").exists())

    def test_role_group_changes_when_role_changes(self):
        user = User.objects.create_user("member", password="StrongPass123!")
        user.role = User.Role.EDITOR
        user.save()
        self.assertTrue(user.groups.filter(name="Editor").exists())
        self.assertFalse(user.groups.filter(name="Reader").exists())


class SubscriptionManagementTests(TestCase):
    """Test that readers can manage subscriptions and other roles cannot."""

    def setUp(self):
        self.reader = User.objects.create_user(
            "reader_sub", password="StrongPass123!"
        )
        self.writer = User.objects.create_user(
            "writer_sub", password="StrongPass123!", role=User.Role.JOURNALIST
        )
        self.publisher = Publisher.objects.create(name="Subscription News")

    def test_reader_can_save_subscriptions(self):
        self.client.force_login(self.reader)
        response = self.client.post(
            "/accounts/subscriptions/",
            {
                "publishers": [str(self.publisher.pk)],
                "journalists": [str(self.writer.pk)],
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(self.publisher, self.reader.subscribed_publishers.all())
        self.assertIn(self.writer, self.reader.subscribed_journalists.all())

    def test_journalist_cannot_manage_reader_subscriptions(self):
        self.client.force_login(self.writer)
        response = self.client.get("/accounts/subscriptions/")
        self.assertEqual(response.status_code, 403)
