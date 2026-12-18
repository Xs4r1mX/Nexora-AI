
from apps.embeddings.contracts.embedding import EmbeddingRequest
from apps.embeddings.exceptions import EmbeddingValidationException
from apps.embeddings.providers.factory import (
    EmbeddingProviderFactory,
)


class EmbeddingService:

    @classmethod
    def generate_embeddings(
        cls,
        texts: list[str],
        *,
        task_type: str = "RETRIEVAL_DOCUMENT",
        provider: str | None = None,
    ):

        if not texts:
            raise EmbeddingValidationException(
                "At least one text is required."
            )

        if any(not isinstance(text, str) or not text.strip() for text in texts):
            raise EmbeddingValidationException(
                "Texts must be non-empty strings."
            )

        requests = [
            EmbeddingRequest(
                text=text,
                task_type=task_type,
            )
            for text in texts
        ]

        embedding_provider = EmbeddingProviderFactory.get_provider(provider)

        return embedding_provider.embed_many(requests)
