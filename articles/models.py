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

    def save(self, *args, **kwargs):
        """Reset approval when an approved article's content changes."""
        update_fields = kwargs.get("update_fields")

        if self.pk:
            original = type(self).objects.filter(pk=self.pk).values(
                "title", "content"
            ).first()

            if original:
                title_changed = (
                    self.title != original["title"]
                    and (
                        update_fields is None
                        or "title" in update_fields
                    )
                )
                content_changed = (
                    self.content != original["content"]
                    and (
                        update_fields is None
                        or "content" in update_fields
                    )
                )

                if title_changed or content_changed:
                    self.approved = False
                    self.approved_by = None

                    if update_fields is not None:
                        kwargs["update_fields"] = (
                            set(update_fields) | {"approved", "approved_by"}
                        )

        super().save(*args, **kwargs)

    def __str__(self):
        """Return the article title."""
        return self.title
