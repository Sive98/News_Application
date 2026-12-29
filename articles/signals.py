import logging

import requests
from django.conf import settings
from django.core.mail import send_mail
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from articles.models import Article

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=Article)
def remember_previous_approval(sender, instance, **kwargs):
    """Remember approval state so notifications only run on first approval."""
    instance._was_approved = False
    if instance.pk:
        instance._was_approved = sender.objects.filter(
            pk=instance.pk, approved=True
        ).exists()


@receiver(post_save, sender=Article)
def notify_after_approval(sender, instance, created, **kwargs):
    """Email subscribers and log newly approved articles
    through the internal API."""
    if not instance.approved or getattr(instance, "_was_approved", False):
        return

    recipients = set()
    if instance.author.email:
        recipients.add(instance.author.email)

    if instance.publisher_id:
        publisher_emails = (
            instance.publisher.subscribers.filter(is_active=True)
            .exclude(email="")
            .values_list("email", flat=True)
        )
        recipients.update(publisher_emails)

    journalist_emails = (
        instance.author.journalist_subscribers.filter(is_active=True)
        .exclude(email="")
        .values_list("email", flat=True)
    )
    recipients.update(journalist_emails)

    if recipients:
        try:
            send_mail(
                subject=f"Approved article: {instance.title}",
                message=(
                    f"{instance.title}\n\n{instance.content}\n\n"
                    f"Author: {instance.author.username}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=sorted(recipients),
                fail_silently=False,
            )
        except Exception:
            logger.exception(
                "Unable to send approval email for article %s", instance.pk
            )

    payload = {
        "article_id": instance.pk,
        "title": instance.title,
        "author": instance.author.username,
        "publisher": instance.publisher.name if instance.publisher else None,
    }
    try:
        response = requests.post(
            settings.INTERNAL_API_URL,
            json=payload,
            headers={"X-Internal-Secret": settings.INTERNAL_API_SECRET},
            timeout=5,
        )
        response.raise_for_status()
    except requests.RequestException:
        logger.exception("Unable to log approval for article %s", instance.pk)
