
from django.conf import settings

from apps.documents.models import Document
from apps.embeddings.services.embedding_service import EmbeddingService
from apps.vectorstore.contracts import VectorRecord
from apps.vectorstore.services import VectorStoreService


class DocumentIndexingService:

    @classmethod
    def index_document(cls, document: Document) -> int:
        chunks = list(
            document.chunks.all().order_by("chunk_index")
        )

        if not chunks:
            return 0

        batch_size = settings.DOCUMENT_EMBEDDING_BATCH_SIZE
        collection_name = settings.CHROMA_COLLECTION_NAME

        indexed_ids = []

        try:
            for start in range(0, len(chunks), batch_size):
                batch = chunks[start:start + batch_size]

                embedding_results = EmbeddingService.generate_embeddings(
                    texts=[chunk.content for chunk in batch],
                    task_type="RETRIEVAL_DOCUMENT",
                )

                records = [
                    VectorRecord(
                        id=str(chunk.uuid),
                        embedding=embedding.embedding,
                        text=chunk.content,
                        metadata={
                            "user_id": document.user_id,
                            "document_id": str(document.uuid),
                            "chunk_index": chunk.chunk_index,
                        },
                    )
                    for chunk, embedding in zip(
                        batch,
                        embedding_results,
                        strict=True,
                    )
                ]

                VectorStoreService.upsert(
                    collection_name=collection_name,
                    records=records,
                )

                indexed_ids.extend(record.id for record in records)

        except Exception:
            if indexed_ids:
                VectorStoreService.delete(
                    collection_name=collection_name,
                    ids=indexed_ids,
                )

            raise

        return len(chunks)
