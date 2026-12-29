from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from newsletters.forms import NewsletterForm
from newsletters.models import Newsletter


@login_required
def newsletter_list(request):
    """Display newsletters to authenticated users."""
    newsletters = Newsletter.objects.prefetch_related("articles", "author")
    if request.user.role == User.Role.READER:
        newsletters = newsletters.filter(articles__approved=True).distinct()
    return render(
        request, "newsletters/list.html", {"newsletters": newsletters}
    )


@login_required
def newsletter_detail(request, pk):
    """Display a newsletter and its approved articles to readers."""
    queryset = Newsletter.objects.prefetch_related("articles")
    if request.user.role == User.Role.READER:
        queryset = queryset.filter(articles__approved=True).distinct()
    newsletter = get_object_or_404(queryset, pk=pk)
    articles = newsletter.articles.all()
    if request.user.role == User.Role.READER:
        articles = articles.filter(approved=True)
    return render(
        request,
        "newsletters/detail.html",
        {
            "newsletter": newsletter,
            "articles": articles,
        },
    )


@login_required
def newsletter_create(request):
    """Allow journalists and editors to create newsletters."""
    if request.user.role not in (User.Role.JOURNALIST, User.Role.EDITOR):
        raise PermissionDenied
    form = NewsletterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        newsletter = form.save(commit=False)
        newsletter.author = request.user
        newsletter.save()
        form.save_m2m()
        messages.success(request, "Newsletter created.")
        return redirect("newsletter-detail", pk=newsletter.pk)
    return render(
        request,
        "newsletters/form.html",
        {"form": form, "heading": "Create newsletter"},
    )


@login_required
def newsletter_edit(request, pk):
    """Allow a newsletter author or editor to update a newsletter."""
    newsletter = get_object_or_404(Newsletter, pk=pk)
    if (
        newsletter.author_id != request.user.id
        and request.user.role != User.Role.EDITOR
    ):
        raise PermissionDenied
    form = NewsletterForm(request.POST or None, instance=newsletter)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Newsletter updated.")
        return redirect("newsletter-detail", pk=newsletter.pk)
    return render(
        request,
        "newsletters/form.html",
        {"form": form, "heading": "Edit newsletter"},
    )


@login_required
def newsletter_delete(request, pk):
    """Allow a newsletter author or editor to delete a newsletter."""
    newsletter = get_object_or_404(Newsletter, pk=pk)
    if request.method == "POST":
        if (
            newsletter.author_id != request.user.id
            and request.user.role != User.Role.EDITOR
        ):
            raise PermissionDenied
        newsletter.delete()
        messages.success(request, "Newsletter deleted.")
        return redirect("newsletter-list")
    return render(
        request, "newsletters/confirm_delete.html", {"newsletter": newsletter}
    )
