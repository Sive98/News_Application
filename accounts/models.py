from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom account with an explicit application role and subscriptions."""

    class Role(models.TextChoices):
        """Available roles within the news application."""

        READER = "READER", "Reader"
        JOURNALIST = "JOURNALIST", "Journalist"
        EDITOR = "EDITOR", "Editor"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.READER,
    )
    subscribed_publishers = models.ManyToManyField(
        "publishers.Publisher",
        blank=True,
        related_name="subscribers",
        help_text="Publishers followed by this reader.",
    )
    subscribed_journalists = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=False,
        related_name="journalist_subscribers",
        limit_choices_to={"role": "JOURNALIST"},
        help_text="Journalists followed by this reader.",
    )

    def __str__(self):
        """Return the username and its displayed application role."""
        return f"{self.username} ({self.get_role_display()})"
