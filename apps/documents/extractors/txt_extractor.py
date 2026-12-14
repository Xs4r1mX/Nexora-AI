from common.exceptions import DocumentValidationException
from apps.documents.extractors import BaseDocumentExtractor


class TXTExtractor(BaseDocumentExtractor):

    def extract(self, file_content: bytes) -> dict:

        if b"\x00" in file_content:
            raise DocumentValidationException(
                "Invalid text file content."
            )

        try:
            text = file_content.decode("utf-8-sig")

        except UnicodeDecodeError as exc:
            raise DocumentValidationException(
                "Text file must use UTF-8 encoding."
            ) from exc

        return {
            "text": text,
            "page_count": 0,
        }