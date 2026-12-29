from django.urls import path
from publishers import views

urlpatterns = [
    path("", views.publisher_list, name="publisher-list"),
    path("<int:pk>/", views.publisher_detail, name="publisher-detail"),
]
