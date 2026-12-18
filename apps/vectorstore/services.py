
from apps.vectorstore.contracts import (
    VectorRecord,
    VectorSearchResult,
)
from apps.vectorstore.providers.factory import VectorStoreFactory


class VectorStoreService:

    @classmethod
    def upsert(
        cls,
        collection_name: str,
        records: list[VectorRecord],
        *,
        provider: str | None = None,
    ) -> None:

        vector_store = VectorStoreFactory.get_provider(provider)

        vector_store.upsert(
            collection_name=collection_name,
            records=records,
        )

    @classmethod
    def search(
        cls,
        collection_name: str,
        query_embedding: list[float],
        *,
        limit: int = 5,
        filters: dict | None = None,
        provider: str | None = None,
    ) -> list[VectorSearchResult]:

        vector_store = VectorStoreFactory.get_provider(provider)

        return vector_store.search(
            collection_name=collection_name,
            query_embedding=query_embedding,
            limit=limit,
            filters=filters,
        )

    @classmethod
    def delete(
        cls,
        collection_name: str,
        ids: list[str],
        *,
        provider: str | None = None,
    ) -> None:

        vector_store = VectorStoreFactory.get_provider(provider)

        vector_store.delete(
            collection_name=collection_name,
            ids=ids,
        )
