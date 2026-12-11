
from django.db import models

from common.models.base import BaseModel


class AIModel(BaseModel):

    class Provider(models.TextChoices):
        OPENAI = "openai", "OpenAI"
        OPENROUTER = "openrouter", "OpenRouter"

    provider = models.CharField(
        max_length=30,
        choices=Provider.choices,
    )

    model_id = models.CharField(max_length=150)

    display_name = models.CharField(max_length=150)

    description = models.TextField(blank=True, default="")

    context_window = models.PositiveIntegerField()

    max_output_tokens = models.PositiveIntegerField()

    supports_streaming = models.BooleanField(default=False)

    supports_tools = models.BooleanField(default=False)

    supports_vision = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "ai_models"
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "model_id"],
                name="unique_provider_model_id",
            ),
        ]
        indexes = [
            models.Index(
                fields=["provider", "is_active"],
                name="ai_model_provider_active_idx",
            ),
        ]
        ordering = ["provider", "display_name"]

    def __str__(self):
        return f"{self.provider}/{self.model_id}"
