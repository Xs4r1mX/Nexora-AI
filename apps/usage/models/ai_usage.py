
from django.conf import settings
from django.db import models

from common.models.base import BaseModel


class AIUsageRecord(BaseModel):

    class Operation(models.TextChoices):
        CHAT = "chat", "Chat"
        DOCUMENT_CHAT = "document_chat", "Document Chat"
        AGENT = "agent", "Agent"
        WORKFLOW = "workflow", "Workflow"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_usage_records",
    )

    conversation = models.ForeignKey(
        "conversations.Conversation",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="usage_records",
    )

    message = models.ForeignKey(
        "conversations.Message",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="usage_records",
    )

    operation = models.CharField(
        max_length=30,
        choices=Operation.choices,
    )

    provider = models.CharField(max_length=30)
    model = models.CharField(max_length=100)

    input_tokens = models.PositiveIntegerField(default=0)
    output_tokens = models.PositiveIntegerField(default=0)
    total_tokens = models.PositiveIntegerField(default=0)

    input_cost = models.DecimalField(
        max_digits=16,
        decimal_places=10,
        default=0,
    )

    output_cost = models.DecimalField(
        max_digits=16,
        decimal_places=10,
        default=0,
    )

    total_cost = models.DecimalField(
        max_digits=16,
        decimal_places=10,
        default=0,
    )

    currency = models.CharField(
        max_length=3,
        default="USD",
    )

    class Meta:
        db_table = "ai_usage_records"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["user", "-created_at"],
                name="usage_user_created_idx",
            ),
            models.Index(
                fields=["conversation", "-created_at"],
                name="usage_conv_created_idx",
            ),
            models.Index(
                fields=["provider", "model"],
                name="usage_provider_model_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user_id} - {self.provider}/{self.model}"
