from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Configure the accounts application."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"

    def ready(self):
        """Load account signal handlers."""
        import accounts.signals  # noqa: F401
