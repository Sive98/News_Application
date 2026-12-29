from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Newsletter(models.Model):
    """A curated collection of articles created by a journalist or editor."""

    title = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="newsletters",
    )
    articles = models.ManyToManyField(
        "articles.Article",
        blank=True,
        related_name="newsletters",
    )

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        """Restrict newsletter authorship to journalists and editors."""
        super().clean()
        if self.author_id and self.author.role not in ("JOURNALIST", "EDITOR"):
            raise ValidationError(
                {
                    "author": (
                        "Only journalists and editors may "
                        "create newsletters."
                    )
                }
            )

    def __str__(self):
        """Return the newsletter title."""
        return self.title
