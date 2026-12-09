
from typing import Type

from common.exceptions import AIProviderConfigurationException
from apps.ai.providers.base import BaseAIProvider
from apps.ai.providers.openai import OpenAIProvider
from apps.ai.providers.openrouter import OpenRouterProvider


class AIProviderFactory:

    _providers: dict[str, Type[BaseAIProvider]] = {
        "openai": OpenAIProvider,
        "openrouter": OpenRouterProvider,
    }

    @classmethod
    def register_provider(
        cls,
        name: str,
        provider_class: Type[BaseAIProvider],
    ) -> None:
        if not name or not name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not issubclass(provider_class, BaseAIProvider):
            raise TypeError(
                "Provider must inherit from BaseAIProvider."
            )

        cls._providers[name.strip().lower()] = provider_class

    @classmethod
    def get_provider(cls, name: str) -> BaseAIProvider:
        provider_name = name.strip().lower()

        provider_class = cls._providers.get(provider_name)

        if provider_class is None:
            raise AIProviderConfigurationException(
                f"Unsupported AI provider: {provider_name}"
            )

        return provider_class()

    @classmethod
    def get_available_providers(cls) -> list[str]:
        return list(cls._providers.keys())
