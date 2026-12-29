from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from accounts.models import User

ROLE_GROUPS = {
    User.Role.READER: "Reader",
    User.Role.JOURNALIST: "Journalist",
    User.Role.EDITOR: "Editor",
}


@receiver(post_migrate)
def create_role_groups(sender, **kwargs):
    """Create role groups and assign model-level permissions.
    after migrations."""
    if sender.name != "newsletters":
        return
    models_by_name = {
        "article": ("articles", "article"),
        "newsletter": ("newsletters", "newsletter"),
        "publisher": ("publishers", "publisher"),
    }
    for role, group_name in ROLE_GROUPS.items():
        group, _ = Group.objects.get_or_create(name=group_name)
        group.permissions.clear()
        for model_name, (app_label, codename_name) in models_by_name.items():
            permissions = Permission.objects.filter(
                content_type__app_label=app_label,
                content_type__model=model_name,
            )
            if role == User.Role.READER:
                allowed = ["view"]
            elif role == User.Role.EDITOR:
                allowed = ["view", "change", "delete"]
                if model_name == "publisher":
                    allowed = ["view"]
            else:
                allowed = ["view", "add", "change", "delete"]
                if model_name == "publisher":
                    allowed = ["view"]
            group.permissions.add(
                *permissions.filter(
                    codename__regex=r"^(" + "|".join(allowed) + r")_"
                )
            )
            if role == User.Role.EDITOR and model_name == "article":
                group.permissions.add(
                    *permissions.filter(codename="approve_article")
                )


@receiver(post_save, sender=User)
def assign_role_group(sender, instance, created, **kwargs):
    """Keep each user's Django group aligned with the selected role."""
    group_name = ROLE_GROUPS[instance.role]
    group, _ = Group.objects.get_or_create(name=group_name)
    instance.groups.remove(
        *Group.objects.filter(name__in=ROLE_GROUPS.values())
    )
    instance.groups.add(group)
    if instance.role != User.Role.READER:
        instance.subscribed_publishers.clear()
        instance.subscribed_journalists.clear()
