from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from publishers.models import Publisher


@login_required
def publisher_list(request):
    """Display registered publishers to authenticated users."""
    return render(
        request,
        "publishers/list.html",
        {"publishers": Publisher.objects.all()},
    )


@login_required
def publisher_detail(request, pk):
    """Display a publisher and its approved articles."""
    publisher = get_object_or_404(Publisher, pk=pk)
    articles = publisher.articles.filter(approved=True).select_related(
        "author"
    )
    return render(
        request,
        "publishers/detail.html",
        {"publisher": publisher, "articles": articles},
    )
