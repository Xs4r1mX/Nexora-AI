from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone

from common.constants import EmailTopic
from common.exceptions import EmailDeliveryException
from apps.notifications.models import OutboundEmail, OutboundEmailStatus


class EmailService:

    @staticmethod
    def send_email(
        *,
        topic,
        subject,
        recipient,
        html_template,
        text_template,
        context=None,
        user=None,
    ):
        """
        Render a topic template and send it through Django's email backend.

        A delivery row is written for both success and failure.
        The raw message body is not stored.
        """

        if topic not in EmailTopic.values():
            raise ValueError(f"Unknown email topic: {topic}")

        merged_context = {
            "frontend_url": settings.FRONTEND_URL,
            "platform_name": getattr(settings, "PLATFORM_NAME", "Nexora AI"),
            "logo_url": getattr(settings, "PLATFORM_LOGO_URL", ""),
            "year": timezone.now().year,
        }
        if context:
            merged_context.update(context)

        try:
            text_body = render_to_string(text_template, merged_context)
            html_body = render_to_string(html_template, merged_context)

            message = EmailMultiAlternatives(
                subject=subject,
                body=text_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[recipient],
            )
            message.attach_alternative(html_body, "text/html")
            message.send(fail_silently=False)
        except Exception as exc:
            EmailService._log(
                topic=topic,
                recipient=recipient,
                subject=subject,
                status=OutboundEmailStatus.FAILED,
                error_message=str(exc),
                user=user,
            )
            raise EmailDeliveryException() from exc

        EmailService._log(
            topic=topic,
            recipient=recipient,
            subject=subject,
            status=OutboundEmailStatus.SENT,
            user=user,
        )

    @staticmethod
    def _log(
        *,
        topic,
        recipient,
        subject,
        status,
        user=None,
        error_message="",
    ):
        OutboundEmail.objects.create(
            topic=topic,
            recipient=recipient,
            subject=subject,
            status=status,
            error_message=(error_message or "")[:2000],
            user=user,
        )
