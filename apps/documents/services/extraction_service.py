
from common.exceptions import DocumentValidationException
from apps.documents.extractors.factory import (
    DocumentExtractorFactory,
)


class DocumentExtractionService:

    @staticmethod
    def extract_text(
        *,
        file_content: bytes,
        file_type: str,
    ) -> dict:

        if not file_content:
            raise DocumentValidationException(
                "Document is empty."
            )

        extractor = DocumentExtractorFactory.get_extractor(file_type)

        return extractor.extract(file_content)
