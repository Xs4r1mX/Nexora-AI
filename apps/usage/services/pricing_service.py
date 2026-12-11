
from decimal import Decimal

from apps.usage.models import ModelPricing


class PricingService:

    @staticmethod
    def get_model_pricing(
        *,
        provider: str,
        model: str,
    ) -> ModelPricing | None:
        return ModelPricing.objects.filter(
            provider=provider,
            model=model,
            is_active=True,
        ).first()

    @staticmethod
    def calculate_cost(
        *,
        input_tokens: int,
        output_tokens: int,
        pricing: ModelPricing,
    ) -> dict[str, Decimal]:

        million = Decimal("1000000")

        input_cost = (
            Decimal(input_tokens)
            * pricing.input_cost_per_million
            / million
        )

        output_cost = (
            Decimal(output_tokens)
            * pricing.output_cost_per_million
            / million
        )

        total_cost = input_cost + output_cost

        return {
            "input_cost": input_cost,
            "output_cost": output_cost,
            "total_cost": total_cost,
        }
