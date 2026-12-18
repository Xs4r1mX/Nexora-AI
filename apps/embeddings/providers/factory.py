
from django.conf import settings

from apps.embeddings.exceptions import (
    EmbeddingConfigurationException,
)
from apps.embeddings.providers.base import (
    BaseEmbeddingProvider,
)
from apps.embeddings.providers.gemini import (
    GeminiEmbeddingProvider,
)


class EmbeddingProviderFactory:

    _providers: dict[str, type[BaseEmbeddingProvider]] = {
        "gemini": GeminiEmbeddingProvider,
    }

    @classmethod
    def get_provider(
        cls,
        provider: str | None = None,
    ) -> BaseEmbeddingProvider:

        provider_name = (
            provider or settings.DEFAULT_EMBEDDING_PROVIDER
        ).strip().lower()

        provider_class = cls._providers.get(provider_name)

        if not provider_class:
            raise EmbeddingConfigurationException(
                f"Unsupported embedding provider: {provider_name}"
            )

        return provider_class()
