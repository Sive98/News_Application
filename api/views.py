import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework import generics, permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from articles.models import Article
from newsletters.models import Newsletter
from publishers.models import Publisher
from api.permissions import (
    ArticleObjectPermission,
    IsEditor,
    IsJournalist,
    NewsletterObjectPermission,
)
from api.models import ApprovedArticleLog
from api.serializers import (
    ArticleSerializer,
    NewsletterSerializer,
    PublisherSerializer,
    UserSerializer,
)

logger = logging.getLogger(__name__)


class TokenLoginView(APIView):
    """Exchange valid username/password credentials for a DRF token."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        """Authenticate credentials and return an API token."""
        from django.contrib.auth import authenticate

        user = authenticate(
            username=request.data.get("username"),
            password=request.data.get("password"),
        )
        if user is None or not user.is_active:
            return Response(
                {"detail": "Invalid username or password."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"token": token.key, "user": UserSerializer(user).data}
        )


class ArticleViewSet(viewsets.ModelViewSet):
    """Provide approved article retrieval and role-protected CRUD
    operations."""

    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticated, ArticleObjectPermission]

    def get_queryset(self):
        """Limit listings to approved content and journalists own drafts."""
        queryset = Article.objects.select_related(
            "author", "publisher", "approved_by"
        )
        user = self.request.user
        if user.role == User.Role.EDITOR:
            return queryset
        if user.role == User.Role.JOURNALIST:
            return queryset.filter(
                Q(approved=True) | Q(author=user)
            ).distinct()
        return queryset.filter(approved=True)

    def get_permissions(self):
        """Require journalists to create and authors/editors to modify
    records."""
        if self.action == "create":
            return [permissions.IsAuthenticated(), IsJournalist()]
        return super().get_permissions()

    def perform_create(self, serializer):
        """Save a new article with the current user as its author."""
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        """Update an article when the user has permission."""
        instance = self.get_object()
        if (
            instance.author_id != self.request.user.id
            and self.request.user.role != User.Role.EDITOR
        ):
            raise PermissionDenied("You may only update your own articles.")
        serializer.save()

    def perform_destroy(self, instance):
        """Delete an article when the user has permission."""
        if (
            instance.author_id != self.request.user.id
            and self.request.user.role != User.Role.EDITOR
        ):
            raise PermissionDenied("You may only delete your own articles.")
        instance.delete()


class SubscribedArticlesView(generics.ListAPIView):
    """Return approved articles from the authenticated reader subscriptions."""

    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Return approved articles from the reader subscriptions."""
        user = self.request.user
        if user.role != User.Role.READER:
            raise PermissionDenied(
                "Only readers can retrieve subscribed articles."
            )
        return (
            Article.objects.filter(approved=True)
            .filter(
                Q(publisher__in=user.subscribed_publishers.all())
                | Q(author__in=user.subscribed_journalists.all())
            )
            .select_related("author", "publisher")
            .distinct()
        )


class NewsletterViewSet(viewsets.ModelViewSet):
    """Provide authenticated newsletter retrieval and author/editor CRUD."""

    serializer_class = NewsletterSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        NewsletterObjectPermission,
    ]

    def get_queryset(self):
        """Return newsletters according to the user role."""
        queryset = Newsletter.objects.prefetch_related(
            "articles"
        ).select_related("author")
        if self.request.user.role == User.Role.READER:
            return queryset.filter(articles__approved=True).distinct()
        return queryset

    def get_permissions(self):
        """Return the permissions required for the current action."""
        if self.action in ("create",):
            return [
                permissions.IsAuthenticated(),
                permissions.IsAuthenticated(),
            ]
        return super().get_permissions()

    def perform_create(self, serializer):
        """Create a newsletter under the current user account."""
        if self.request.user.role not in (
            User.Role.JOURNALIST,
            User.Role.EDITOR,
        ):
            raise PermissionDenied(
                "Only journalists and editors may create newsletters."
            )
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        """Update a newsletter when the user has permission."""
        instance = self.get_object()
        if (
            instance.author_id != self.request.user.id
            and self.request.user.role != User.Role.EDITOR
        ):
            raise PermissionDenied("You may only update your own newsletters.")
        serializer.save()

    def perform_destroy(self, instance):
        """Delete a newsletter when the user has permission."""
        if (
            instance.author_id != self.request.user.id
            and self.request.user.role != User.Role.EDITOR
        ):
            raise PermissionDenied("You may only delete your own newsletters.")
        instance.delete()


class PublisherListView(generics.ListAPIView):
    """List publishers to authenticated API clients."""

    queryset = Publisher.objects.prefetch_related("editors", "journalists")
    serializer_class = PublisherSerializer
    permission_classes = [permissions.IsAuthenticated]


class UserListView(generics.ListAPIView):
    """Allow editors to list user profiles without password data."""

    queryset = get_user_model().objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsEditor]


@api_view(["POST"])
@authentication_classes([])
@permission_classes([permissions.AllowAny])
def approved_article_log(request):
    """Accept internal approval events protected by a shared secret header."""
    supplied_secret = request.headers.get("X-Internal-Secret", "")
    if supplied_secret != settings.INTERNAL_API_SECRET:
        return Response(
            {"detail": "Invalid internal secret."},
            status=status.HTTP_403_FORBIDDEN,
        )
    article_id = request.data.get("article_id")
    try:
        article = Article.objects.get(pk=article_id, approved=True)
    except (Article.DoesNotExist, ValueError, TypeError):
        return Response(
            {"detail": "Approved article not found."},
            status=status.HTTP_404_NOT_FOUND,
        )
    log_entry = ApprovedArticleLog.objects.create(
        article=article,
        response_status=status.HTTP_201_CREATED,
    )
    logger.info(
        "Approval logged for article %s (event %s)", article.pk, log_entry.pk
    )
    return Response(
        {
            "message": "Approved article logged.",
            "article_id": article.pk,
            "log_id": log_entry.pk,
        },
        status=status.HTTP_201_CREATED,
    )
