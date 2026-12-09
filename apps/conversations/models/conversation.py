
from django.conf import settings
from django.db import models

from common.models.base import BaseModel


class Conversation(BaseModel):

    class Provider(models.TextChoices):
        OPENAI = "openai", "OpenAI"
        OPENROUTER = "openrouter", "OpenRouter"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversations",
    )

    title = models.CharField(
        max_length=200,
        default="New conversation",
    )

    provider = models.CharField(
        max_length=30,
        choices=Provider.choices,
        default=Provider.OPENROUTER,
    )

    model = models.CharField(
        max_length=100,
        blank=True,
        default="",
    )

    system_prompt = models.TextField(
        blank=True,
        default="",
    )

    generation_settings = models.JSONField(
        default=dict,
        blank=True,
    )

    context_summary = models.TextField(
        blank=True,
        default="",
    )

    last_message_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "conversations_conversation"
        ordering = ["-last_message_at", "-created_at"]
        indexes = [
            models.Index(
                fields=["user", "-last_message_at"],
                name="conv_user_last_msg_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.user_id})"
