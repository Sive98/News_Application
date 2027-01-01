
"""Define URL routes for the News Application API."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from api.views import (
    ArticleViewSet,
    NewsletterViewSet,
    PublisherListView,
    SubscribedArticlesView,
    TokenLoginView,
    UserListView,
    approved_article_log,
)

app_name = "api"

router = DefaultRouter()
router.register("articles", ArticleViewSet, basename="article")
router.register("newsletters", NewsletterViewSet, basename="newsletter")

urlpatterns = [
    path("token/", obtain_auth_token, name="api-token"),
    path("login/", TokenLoginView.as_view(), name="api-login"),
    path(
        "articles/subscribed/",
        SubscribedArticlesView.as_view(),
        name="subscribed-articles",
    ),
    path("publishers/", PublisherListView.as_view(), name="api-publishers"),
    path("users/", UserListView.as_view(), name="api-users"),
    path("approved/", approved_article_log, name="approved-article-log"),
    path("", include(router.urls)),
]
