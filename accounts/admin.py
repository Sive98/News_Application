from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group

from accounts.models import User
from accounts.signals import ROLE_GROUPS


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Expose custom roles and subscriptions in Django admin."""

    fieldsets = UserAdmin.fieldsets + (
        (
            "News application",
            {
                "fields": (
                    "role",
                    "subscribed_publishers",
                    "subscribed_journalists",
                )
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "News application",
            {
                "fields": ("role",),
            },
        ),
    )

    list_display = ("username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")

    def save_related(self, request, form, formsets, change):
        """Ensure the user's group matches their application role."""
        super().save_related(request, form, formsets, change)

        user = form.instance
        group_name = ROLE_GROUPS[user.role]
        group, _ = Group.objects.get_or_create(name=group_name)

        role_groups = Group.objects.filter(
            name__in=ROLE_GROUPS.values()
        )
        user.groups.remove(*role_groups)
        user.groups.add(group)
