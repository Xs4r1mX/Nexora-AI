
from django.db import models

from common.models.base import BaseModel


class ModelPricing(BaseModel):

    provider = models.CharField(max_length=30)
    model = models.CharField(max_length=100)

    input_cost_per_million = models.DecimalField(
        max_digits=16,
        decimal_places=8,
    )

    output_cost_per_million = models.DecimalField(
        max_digits=16,
        decimal_places=8,
    )

    currency = models.CharField(
        max_length=3,
        default="USD",
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "ai_model_pricing"
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "model"],
                name="unique_provider_model_pricing",
            ),
        ]
        indexes = [
            models.Index(
                fields=["provider", "model", "is_active"],
                name="pricing_provider_model_idx",
            ),
        ]

    def __str__(self):
        return f"{self.provider}/{self.model}"
