from django.conf import settings
from django.db import models

from common.models.base import BaseModel


class OutboundEmailStatus(models.TextChoices):
    SENT = "sent", "Sent"
    FAILED = "failed", "Failed"


class OutboundEmail(BaseModel):
    """
    Delivery log for outbound email.

    Stores topic, recipient, subject, and status only.
    Message bodies and tokens are never persisted.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="outbound_emails",
    )

    topic = models.CharField(max_length=64, db_index=True)

    recipient = models.EmailField()

    subject = models.CharField(max_length=255)

    status = models.CharField(
        max_length=16,
        choices=OutboundEmailStatus.choices,
        db_index=True,
    )

    error_message = models.TextField(blank=True)

    class Meta:
        db_table = "notifications_outbound_emails"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.topic} -> {self.recipient} ({self.status})"
