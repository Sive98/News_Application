from rest_framework.permissions import BasePermission, SAFE_METHODS

from accounts.models import User


class IsJournalist(BasePermission):
    """Permit write access only to journalist accounts."""

    def has_permission(self, request, view):
        """Check whether the authenticated user is a journalist."""
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.JOURNALIST
        )


class IsEditor(BasePermission):
    """Permit access only to editor accounts."""

    def has_permission(self, request, view):
        """Check whether the authenticated user is an editor."""
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.EDITOR
        )


class ArticleObjectPermission(BasePermission):
    """Allow article changes to its journalist author or an editor."""

    def has_object_permission(self, request, view, obj):
        """Check whether the user may view or modify this article."""
        if request.method in SAFE_METHODS:
            return (
                obj.approved
                or obj.author_id == request.user.id
                or request.user.role == User.Role.EDITOR
            )
        return (
            obj.author_id == request.user.id
            or request.user.role == User.Role.EDITOR
        )


class NewsletterObjectPermission(BasePermission):
    """Allow newsletter changes to its author or an editor."""

    def has_object_permission(self, request, view, obj):
        """Check whether the user may view or modify this newsletter."""
        if request.method in SAFE_METHODS:
            return True
        return (
            obj.author_id == request.user.id
            or request.user.role == User.Role.EDITOR
        )
