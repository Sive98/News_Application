from django.urls import path
from newsletters import views

urlpatterns = [
    path("", views.newsletter_list, name="newsletter-list"),
    path("create/", views.newsletter_create, name="newsletter-create"),
    path("<int:pk>/", views.newsletter_detail, name="newsletter-detail"),
    path("<int:pk>/edit/", views.newsletter_edit, name="newsletter-edit"),
    path(
        "<int:pk>/delete/", views.newsletter_delete, name="newsletter-delete"
    ),
]
