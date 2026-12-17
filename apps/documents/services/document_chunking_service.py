
from django.db import transaction

from apps.documents.models import Document, DocumentChunk


class DocumentChunkService:

    @staticmethod
    def replace_document_chunks(
        *,
        document: Document,
        chunks: list[dict],
    ) -> list[DocumentChunk]:

        with transaction.atomic():
            DocumentChunk.objects.filter(
                document=document
            ).delete()

            document_chunks = [
                DocumentChunk(
                    document=document,
                    chunk_index=chunk["index"],
                    content=chunk["text"],
                    token_count=chunk["token_count"],
                    start_token=chunk["start_token"],
                    end_token=chunk["end_token"],
                )
                for chunk in chunks
            ]

            created_chunks = DocumentChunk.objects.bulk_create(
                document_chunks,
                batch_size=500,
            )

            document.total_chunks = len(created_chunks)

            document.save(
                update_fields=[
                    "total_chunks",
                    "updated_at",
                ]
            )

            return created_chunks
