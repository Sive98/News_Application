from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import User
from articles.forms import ArticleForm
from articles.models import Article


def _is_editor(user):
    """Check whether the authenticated user has the editor role."""
    return user.is_authenticated and user.role == User.Role.EDITOR


@login_required
def article_list(request):
    """List approved articles, with a separate view of a journalist's
    own drafts."""
    articles = Article.objects.select_related("author", "publisher")
    if request.user.role == User.Role.JOURNALIST:
        articles = articles.filter(approved=True) | articles.filter(
            author=request.user
        )
    elif request.user.role != User.Role.EDITOR:
        articles = articles.filter(approved=True)
    return render(
        request, "articles/list.html", {"articles": articles.distinct()}
    )


@login_required
def article_detail(request, pk):
    """Show an approved article, or a draft to its author or an editor."""
    article = get_object_or_404(
        Article.objects.select_related("author", "publisher"), pk=pk
    )
    if (
        not article.approved
        and article.author_id != request.user.id
        and not _is_editor(request.user)
    ):
        raise PermissionDenied
    return render(request, "articles/detail.html", {"article": article})


@login_required
def article_create(request):
    """Allow journalists to submit an article for editorial review."""
    if request.user.role != User.Role.JOURNALIST:
        raise PermissionDenied
    form = ArticleForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        article = form.save(commit=False)
        article.author = request.user
        article.save()
        messages.success(request, "Article submitted for editorial review.")
        return redirect("article-detail", pk=article.pk)
    return render(
        request,
        "articles/form.html",
        {"form": form, "heading": "Submit article"},
    )


@login_required
def article_edit(request, pk):
    """Allow the journalist author or an editor to edit an article."""
    article = get_object_or_404(Article, pk=pk)
    if article.author_id != request.user.id and not _is_editor(request.user):
        raise PermissionDenied
    form = ArticleForm(
        request.POST or None, instance=article, user=request.user
    )
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        if _is_editor(request.user) and "approved" not in request.POST:
            updated.approved = article.approved
        updated.save()
        messages.success(request, "Article updated.")
        return redirect("article-detail", pk=article.pk)
    return render(
        request,
        "articles/form.html",
        {"form": form, "heading": "Edit article"},
    )


@login_required
@require_POST
def article_approve(request, pk):
    """Allow editors to approve an article and trigger its
    approval workflow."""
    if not _is_editor(request.user):
        raise PermissionDenied
    article = get_object_or_404(Article, pk=pk)
    article.approved = True
    article.approved_by = request.user
    article.save(update_fields=["approved", "approved_by", "updated_at"])
    messages.success(request, "Article approved and distribution triggered.")
    return redirect("article-detail", pk=article.pk)


@login_required
@require_POST
def article_delete(request, pk):
    """Allow the article author or an editor to delete an article."""
    article = get_object_or_404(Article, pk=pk)
    if article.author_id != request.user.id and not _is_editor(request.user):
        raise PermissionDenied
    article.delete()
    messages.success(request, "Article deleted.")
    return redirect("article-list")
