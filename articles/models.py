from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Article(models.Model):
    """A news story authored by a journalist and optionally published
    by an outlet."""

    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="articles",
        limit_choices_to={"role": "JOURNALIST"},
    )
    publisher = models.ForeignKey(
        "publishers.Publisher",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="articles",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_articles",
        limit_choices_to={"role": "EDITOR"},
    )

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("approve_article", "Can approve article"),
        ]

    def clean(self):
        """Ensure only journalist accounts can author articles."""
        super().clean()
        if self.author_id and self.author.role != "JOURNALIST":
            raise ValidationError(
                {"author": "Article authors must have the Journalist role."}
            )
        if (
            self.approved
            and self.approved_by_id
            and self.approved_by.role != "EDITOR"
        ):
            raise ValidationError(
                {"approved_by": "Only editors may approve articles."}
            )

    def __str__(self):
        """Return the article title."""
        return self.title
