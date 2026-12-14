from io import BytesIO
from zipfile import BadZipFile, ZipFile

from docx import Document as DocxDocument

from common.exceptions import DocumentValidationException
from apps.documents.extractors import BaseDocumentExtractor


class DOCXExtractor(BaseDocumentExtractor):

    def extract(self, file_content: bytes) -> dict:

        try:
            with ZipFile(BytesIO(file_content)) as archive:
                file_names = set(archive.namelist())

                if (
                    "[Content_Types].xml" not in file_names
                    or "word/document.xml" not in file_names
                ):
                    raise DocumentValidationException(
                        "Invalid DOCX file content."
                    )

            document = DocxDocument(BytesIO(file_content))

            content = []

            for paragraph in document.paragraphs:
                if paragraph.text.strip():
                    content.append(paragraph.text)

            for table in document.tables:
                for row in table.rows:
                    cells = [
                        cell.text.strip()
                        for cell in row.cells
                    ]

                    content.append(" | ".join(cells))

            return {
                "text": "\n\n".join(content),
                "page_count": 0,
            }

        except BadZipFile as exc:
            raise DocumentValidationException(
                "Invalid DOCX file content."
            ) from exc