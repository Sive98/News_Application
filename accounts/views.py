from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.views import View

from accounts.forms import RegistrationForm
from accounts.models import User
from publishers.models import Publisher


class RegisterView(View):
    """Register a reader or journalist account."""

    template_name = "accounts/register.html"

    def get(self, request):
        """Display the registration form."""
        if request.user.is_authenticated:
            return redirect("article-list")
        return render(
            request, self.template_name, {"form": RegistrationForm()}
        )

    def post(self, request):
        """Validate registration details and create the new account."""
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account has been created.")
            return redirect("article-list")
        return render(request, self.template_name, {"form": form})


@login_required
def subscriptions(request):
    """Let readers manage their publisher and journalist subscriptions."""
    if request.user.role != User.Role.READER:
        raise PermissionDenied
    if request.method == "POST":
        publisher_ids = request.POST.getlist("publishers")
        journalist_ids = request.POST.getlist("journalists")
        request.user.subscribed_publishers.set(
            Publisher.objects.filter(pk__in=publisher_ids)
        )
        request.user.subscribed_journalists.set(
            User.objects.filter(
                pk__in=journalist_ids,
                role=User.Role.JOURNALIST,
                is_active=True,
            )
        )
        messages.success(request, "Your subscriptions have been updated.")
        return redirect("subscriptions")
    return render(
        request,
        "accounts/subscriptions.html",
        {
            "publishers": Publisher.objects.all(),
            "journalists": User.objects.filter(
                role=User.Role.JOURNALIST, is_active=True
            ).order_by("username"),
            "selected_publishers": list(
                request.user.subscribed_publishers.values_list("pk", flat=True)
            ),
            "selected_journalists": list(
                request.user.subscribed_journalists.values_list(
                    "pk", flat=True
                )
            ),
        },
    )
