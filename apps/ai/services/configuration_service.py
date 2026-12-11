
from dataclasses import dataclass

from apps.ai.config import AIConfig
from common.exceptions import AIProviderConfigurationException
from apps.ai.services.ai_model_service import AIModelService


@dataclass(frozen=True, slots=True)
class AIConfiguration:
    provider: str
    model: str
    temperature: float
    max_output_tokens: int
    top_p: float


class AIConfigurationService:

    @staticmethod
    def resolve(
        *,
        provider: str | None = None,
        model: str | None = None,
        generation_settings: dict | None = None,
    ) -> AIConfiguration:
        defaults = AIConfig.get_defaults()
        settings = generation_settings or {}

        resolved = AIConfiguration(
            provider=provider or defaults.provider,
            model=model or defaults.model,
            temperature=settings.get(
                "temperature", defaults.temperature
            ),
            max_output_tokens=settings.get(
                "max_output_tokens", defaults.max_output_tokens
            ),
            top_p=settings.get("top_p", defaults.top_p),
        )

        AIConfigurationService._validate(resolved)

        model_config = AIModelService.get_model(
            provider=resolved.provider,
            model_id=resolved.model,
        )

        if not model_config:
            raise AIProviderConfigurationException(
                f"Model '{resolved.model}' is not available "
                f"for provider '{resolved.provider}'."
            )

        if resolved.max_output_tokens > model_config.max_output_tokens:
            raise AIProviderConfigurationException(
                f"Requested max_output_tokens "
                f"({resolved.max_output_tokens}) exceeds the model limit "
                f"({model_config.max_output_tokens})."
            )

        return resolved

    @staticmethod
    def _validate(configuration: AIConfiguration) -> None:
        if not configuration.provider.strip():
            raise AIProviderConfigurationException(
                "AI provider cannot be empty."
            )

        if not configuration.model.strip():
            raise AIProviderConfigurationException(
                "AI model cannot be empty."
            )

        if not 0 <= configuration.temperature <= 2:
            raise AIProviderConfigurationException(
                "Temperature must be between 0 and 2."
            )

        if configuration.max_output_tokens <= 0:
            raise AIProviderConfigurationException(
                "Maximum output tokens must be greater than zero."
            )

        if not 0 < configuration.top_p <= 1:
            raise AIProviderConfigurationException(
                "Top P must be greater than 0 and at most 1."
            )
