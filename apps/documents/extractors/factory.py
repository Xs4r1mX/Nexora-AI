
from common.exceptions import DocumentValidationException

from apps.documents.extractors import BaseDocumentExtractor, PDFExtractor, DOCXExtractor, TXTExtractor


class DocumentExtractorFactory:

    _extractors: dict[str, type[BaseDocumentExtractor]] = {
        "pdf": PDFExtractor,
        "docx": DOCXExtractor,
        "txt": TXTExtractor,
    }

    @classmethod
    def get_extractor(cls, file_type: str) -> BaseDocumentExtractor:
        extractor_class = cls._extractors.get(file_type.lower())

        if not extractor_class:
            raise DocumentValidationException(
                f"Unsupported document format: {file_type}"
            )

        return extractor_class()
