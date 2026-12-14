import fitz

from common.exceptions import DocumentValidationException
from apps.documents.extractors import BaseDocumentExtractor


class PDFExtractor(BaseDocumentExtractor):

    def extract(self, file_content: bytes) -> dict:

        if not file_content.startswith(b"%PDF-"):
            raise DocumentValidationException(
                "Invalid PDF file content."
            )

        try:
            with fitz.open(
                stream=file_content,
                filetype="pdf",
            ) as pdf:

                pages = [
                    page.get_text("text")
                    for page in pdf
                ]

                return {
                    "text": "\n\n".join(pages),
                    "page_count": len(pdf),
                }

        except (fitz.FileDataError, RuntimeError) as exc:
            raise DocumentValidationException(
                "Unable to read PDF document."
            ) from exc