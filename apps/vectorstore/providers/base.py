
from abc import ABC, abstractmethod

from apps.vectorstore.contracts import (
    VectorRecord,
    VectorSearchResult,
)


class BaseVectorStore(ABC):

    @abstractmethod
    def upsert(
        self,
        collection_name: str,
        records: list[VectorRecord],
    ) -> None:
        pass

    @abstractmethod
    def search(
        self,
        collection_name: str,
        query_embedding: list[float],
        limit: int = 5,
        filters: dict | None = None,
    ) -> list[VectorSearchResult]:
        pass

    @abstractmethod
    def delete(
        self,
        collection_name: str,
        ids: list[str],
    ) -> None:
        pass
