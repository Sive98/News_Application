from django.contrib import admin
from publishers.models import Publisher


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    """Configure publisher membership management in admin."""

    list_display = ("name", "created_at")
    search_fields = ("name",)
    filter_horizontal = ("editors", "journalists")
