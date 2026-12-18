
import chromadb
from django.conf import settings

from apps.vectorstore.contracts import (
    VectorRecord,
    VectorSearchResult,
)
from apps.vectorstore.exceptions import (
    VectorStoreConfigurationException,
    VectorStoreException,
    VectorStoreValidationException,
)
from apps.vectorstore.providers.base import BaseVectorStore


class ChromaVectorStore(BaseVectorStore):

    def __init__(self):
        try:
            self.client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIRECTORY
            )

        except Exception as exc:
            raise VectorStoreConfigurationException(
                "Unable to initialize ChromaDB."
            ) from exc

    def _get_collection(self, collection_name: str):
        try:
            return self.client.get_or_create_collection(
                name=collection_name,
                metadata={
                    "hnsw:space": settings.CHROMA_DISTANCE_METRIC,
                },
            )
        except Exception as exc:
            raise VectorStoreException(
                "Unable to access ChromaDB collection."
            ) from exc

    def upsert(
        self,
        collection_name: str,
        records: list[VectorRecord],
    ) -> None:

        if not records:
            return

        ids = [record.id for record in records]

        if len(ids) != len(set(ids)):
            raise VectorStoreValidationException(
                "Duplicate vector IDs are not allowed in a batch."
            )

        if any(not record.embedding for record in records):
            raise VectorStoreValidationException(
                "Embeddings cannot be empty."
            )

        if any(not record.text.strip() for record in records):
            raise VectorStoreValidationException(
                "Text cannot be empty."
            )

        collection = self._get_collection(collection_name)

        try:
            collection.upsert(
                ids=ids,
                embeddings=[record.embedding for record in records],
                documents=[record.text for record in records],
                metadatas=[record.metadata for record in records],
            )

        except Exception as exc:
            raise VectorStoreException(
                "Unable to store embeddings in ChromaDB."
            ) from exc

    def search(
        self,
        collection_name: str,
        query_embedding: list[float],
        limit: int = 5,
        filters: dict | None = None,
    ) -> list[VectorSearchResult]:

        if not query_embedding:
            raise VectorStoreValidationException(
                "Query embedding cannot be empty."
            )

        if limit < 1:
            raise VectorStoreValidationException(
                "Search limit must be greater than zero."
            )

        collection = self._get_collection(collection_name)

        try:
            response = collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                where=filters,
                include=["documents", "metadatas", "distances"],
            )

            ids = response["ids"][0]
            documents = response["documents"][0]
            metadatas = response["metadatas"][0]
            distances = response["distances"][0]

            return [
                VectorSearchResult(
                    id=ids[index],
                    text=documents[index] or "",
                    metadata=metadatas[index] or {},
                    score=distances[index],
                )
                for index in range(len(ids))
            ]

        except Exception as exc:
            raise VectorStoreException(
                "Unable to search ChromaDB."
            ) from exc

    def delete(
        self,
        collection_name: str,
        ids: list[str],
    ) -> None:

        if not ids:
            return

        collection = self._get_collection(collection_name)

        try:
            collection.delete(ids=ids)

        except Exception as exc:
            raise VectorStoreException(
                "Unable to delete vectors from ChromaDB."
            ) from exc
