from django.apps import AppConfig


class ArticlesConfig(AppConfig):
    """Configure the articles application."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "articles"

    def ready(self):
        """Load article signal handlers."""
        import articles.signals  # noqa: F401
