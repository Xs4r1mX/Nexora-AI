
from django.db import transaction
from django.utils import timezone

from common.exceptions import DocumentValidationException
from apps.documents.models import Document
from apps.documents.services.document_service import DocumentService
from apps.documents.services import (
    DocumentExtractionService,
)
from apps.documents.services.text_cleaning_service import TextCleanerService
from apps.documents.services.document_chunking_service import DocumentChunkService
from apps.documents.services.text_chunking_service import TextChunker
from apps.documents.services.document_indexing_service import DocumentIndexingService


class DocumentProcessingService:

    @classmethod
    def process_document(cls, *, document: Document) -> Document:
        cls._mark_as_processing(document)

        try:
            file_content = DocumentService.get_document_content(
                document=document,
            )

            extraction_result = DocumentExtractionService.extract_text(
                file_content=file_content,
                file_type=document.file_type,
            )

            cleaned_text = TextCleanerService.clean(
                extraction_result["text"],
            )

            if not cleaned_text:
                raise DocumentValidationException(
                    "No extractable text found in the document."
                )

            chunker = TextChunker()

            chunks = chunker.chunk(cleaned_text)

            if not chunks:
                raise DocumentValidationException(
                    "Document did not produce any chunks."
                )

            DocumentChunkService.replace_document_chunks(
                document=document,
                chunks=chunks,
            )

            DocumentIndexingService.index_document(document)

            return cls._mark_as_ready(
                document=document,
                extracted_text=cleaned_text,
                page_count=extraction_result["page_count"],
            )

        except Exception as exc:
            cls._mark_as_failed(
                document=document,
                reason=str(exc),
            )
            raise

    @staticmethod
    def _mark_as_processing(document: Document) -> None:
        with transaction.atomic():
            locked_document = Document.objects.select_for_update().get(
                id=document.id,
            )

            if locked_document.status != Document.Status.UPLOADED:
                raise DocumentValidationException(
                    "Only uploaded documents can be processed."
                )

            locked_document.status = Document.Status.PROCESSING

            locked_document.save(
                update_fields=["status", "updated_at"],
            )

    @staticmethod
    def _mark_as_ready(
        *,
        document: Document,
        extracted_text: str,
        page_count: int,
    ) -> Document:

        with transaction.atomic():
            locked_document = Document.objects.select_for_update().get(
                id=document.id,
            )

            locked_document.extracted_text = extracted_text
            locked_document.page_count = page_count
            locked_document.status = Document.Status.READY
            locked_document.processed_at = timezone.now()
            locked_document.failure_reason = ""

            locked_document.save(
                update_fields=[
                    "extracted_text",
                    "page_count",
                    "status",
                    "processed_at",
                    "failure_reason",
                    "updated_at",
                ],
            )

            return locked_document

    @staticmethod
    def _mark_as_failed(
        document: Document,
        reason: str,
    ) -> None:

        Document.objects.filter(
            id=document.id,
            status=Document.Status.PROCESSING,
        ).update(
            status=Document.Status.FAILED,
            failure_reason=reason[:2000],
            updated_at=timezone.now(),
        )
