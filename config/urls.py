"""Define the main URL routes for the News Application."""

from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("articles/", include("articles.urls")),
    path("publishers/", include("publishers.urls")),
    path("newsletters/", include("newsletters.urls")),
    path("api/", include("api.urls")),
    path("", RedirectView.as_view(url="/articles/", permanent=False)),
]

