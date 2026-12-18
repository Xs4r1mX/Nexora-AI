
from django.conf import settings

from apps.vectorstore.exceptions import VectorStoreConfigurationException
from apps.vectorstore.providers.base import BaseVectorStore
from apps.vectorstore.providers.chroma_db import ChromaVectorStore


class VectorStoreFactory:

    _providers: dict[str, type[BaseVectorStore]] = {
        "chroma": ChromaVectorStore,
    }

    @classmethod
    def get_provider(
        cls,
        provider: str | None = None,
    ) -> BaseVectorStore:

        provider_name = (
            provider or settings.DEFAULT_VECTOR_STORE
        ).strip().lower()

        provider_class = cls._providers.get(provider_name)

        if not provider_class:
            raise VectorStoreConfigurationException(
                f"Unsupported vector store provider: {provider_name}"
            )

        return provider_class()
