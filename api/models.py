from django.db import models


class ApprovedArticleLog(models.Model):
    """Record internal approval events for approved articles."""

    article = models.ForeignKey(
        "articles.Article",
        on_delete=models.CASCADE,
        related_name="approval_logs",
    )
    response_status = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Describe the article approval log entry."""
        return f"Approval log for article {self.article_id}"
