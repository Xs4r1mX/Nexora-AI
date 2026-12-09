
from dataclasses import dataclass

from django.conf import settings


@dataclass(frozen=True, slots=True)
class AIGenerationDefaults:
    provider: str
    model: str
    temperature: float
    max_output_tokens: int
    top_p: float


class AIConfig:
    @staticmethod
    def get_defaults() -> AIGenerationDefaults:
        return AIGenerationDefaults(
            provider=settings.AI_DEFAULT_PROVIDER,
            model=settings.AI_DEFAULT_MODEL,
            temperature=settings.AI_DEFAULT_TEMPERATURE,
            max_output_tokens=settings.AI_DEFAULT_MAX_OUTPUT_TOKENS,
            top_p=settings.AI_DEFAULT_TOP_P,
        )
