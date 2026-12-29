from django.contrib import admin
from newsletters.models import Newsletter


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    """Configure newsletter management in the admin site."""

    list_display = ("title", "author", "created_at")
    search_fields = ("title", "description", "author__username")
    filter_horizontal = ("articles",)
