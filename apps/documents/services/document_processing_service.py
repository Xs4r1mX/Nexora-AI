
from django.db import transaction
from django.utils import timezone

from common.exceptions import DocumentValidationException
from apps.documents.models import Document
from apps.documents.services.document_service import DocumentService
from apps.documents.services import (
    DocumentExtractionService,
)
from apps.documents.services.text_cleaning_service import TextCleanerService


class DocumentProcessingService:

    @classmethod
    def process_document(cls, *, document: Document) -> Document:

        cls._mark_as_processing(document)

        try:
            file_content = DocumentService.get_document_content(
                document=document
            )

            extraction_result = DocumentExtractionService.extract_text(
                file_content=file_content,
                file_type=document.file_type,
            )

            extraction_result["text"] = TextCleanerService.clean(extraction_result["text"])

            return cls._mark_as_ready(
                document=document,
                extraction_result=extraction_result,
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
            document = Document.objects.select_for_update().get(
                id=document.id
            )

            if document.status != Document.Status.UPLOADED:
                raise DocumentValidationException(
                    "Only uploaded documents can be processed."
                )

            document.status = Document.Status.PROCESSING
            document.save(update_fields=["status", "updated_at"])

    @staticmethod
    def _mark_as_ready(
        *,
        document: Document,
        extraction_result: dict,
    ) -> Document:

        with transaction.atomic():
            document = Document.objects.select_for_update().get(
                id=document.id
            )

            document.extracted_text = extraction_result["text"]
            document.page_count = extraction_result["page_count"]
            document.status = Document.Status.READY
            document.processed_at = timezone.now()

            document.save(
                update_fields=[
                    "extracted_text",
                    "page_count",
                    "status",
                    "processed_at",
                    "updated_at",
                ]
            )

            return document

    @staticmethod
    def _mark_as_failed(
        *,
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
