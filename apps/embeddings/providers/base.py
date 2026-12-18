
from abc import ABC, abstractmethod

from apps.embeddings.contracts.embedding import (
    EmbeddingRequest,
    EmbeddingResponse,
)


class BaseEmbeddingProvider(ABC):

    @abstractmethod
    def embed(
        self,
        requests: list[EmbeddingRequest],
    ) -> list[EmbeddingResponse]:
        pass
