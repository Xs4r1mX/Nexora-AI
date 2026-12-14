from django.db import models

from common.models.base import BaseModel


class DocumentChunk(BaseModel):

    document = models.ForeignKey(
        "documents.Document",
        on_delete=models.CASCADE,
        related_name="chunks",
    )

    chunk_index = models.PositiveIntegerField()

    content = models.TextField()

    token_count = models.PositiveIntegerField()

    start_token = models.PositiveIntegerField()

    end_token = models.PositiveIntegerField()

    class Meta:
        db_table = "document_chunks"

        ordering = ["chunk_index"]

        constraints = [
            models.UniqueConstraint(
                fields=["document", "chunk_index"],
                name="unique_document_chunk_index",
            ),
        ]

        indexes = [
            models.Index(
                fields=["document", "chunk_index"],
                name="doc_chunk_order_idx",
            ),
        ]

    def __str__(self):
        return f"Chunk {self.chunk_index} - {self.document_id}"