
from django.db import models

from common.models.base import BaseModel


class Message(BaseModel):

    class Role(models.TextChoices):
        SYSTEM = "system", "System"
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        INTERRUPTED = "interrupted", "Interrupted"

    conversation = models.ForeignKey(
        "conversations.Conversation",
        on_delete=models.CASCADE,
        related_name="messages",
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
    )

    content = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.COMPLETED,
    )

    provider = models.CharField(
        max_length=30,
        blank=True,
        default="",
    )

    model = models.CharField(
        max_length=100,
        blank=True,
        default="",
    )

    failure_code = models.CharField(
        max_length=100,
        blank=True,
        default="",
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    input_tokens = models.PositiveIntegerField(
        default=0
    )

    output_tokens = models.PositiveIntegerField(
        default=0
    )

    total_tokens = models.PositiveIntegerField(
        default=0
    )

    class Meta:
        db_table = "conversations_message"
        ordering = ["created_at", "id"]
        indexes = [
            models.Index(
                fields=["conversation", "created_at", "id"],
                name="msg_conv_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.role} - {self.conversation_id}"
