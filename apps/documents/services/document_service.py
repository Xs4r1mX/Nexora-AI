
import logging
import mimetypes
import uuid
from pathlib import Path

from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings
from django.db import transaction

from common.exceptions.document import (
    DocumentNotFoundException,
    DocumentStorageException,
    DocumentValidationException,
)
from apps.documents.models import Document
from apps.documents.services.b2_client import get_b2_client


logger = logging.getLogger(__name__)


class DocumentService:

    @staticmethod
    def get_user_documents(*, user):
        return Document.objects.filter(
            user=user,
        ).order_by("-created_at")

    @staticmethod
    def get_user_document(*, user, document_uuid: str) -> Document:
        document = Document.objects.filter(
            user=user,
            uuid=document_uuid,
        ).first()

        if not document:
            raise DocumentNotFoundException(
                "Document not found."
            )

        return document

    @staticmethod
    def delete_document(*, document: Document) -> None:
        client = get_b2_client()

        try:
            client.delete_object(
                Bucket=settings.B2_BUCKET_NAME,
                Key=document.storage_key,
            )

        except (BotoCoreError, ClientError) as exc:
            raise DocumentStorageException(
                "Unable to delete document from storage."
            ) from exc

        document.delete()

    @staticmethod
    def create_upload_request(
        *,
        user,
        title: str,
        original_filename: str,
        file_size: int,
        mime_type: str,
    ) -> dict:

        extension = Path(
            original_filename
        ).suffix.lstrip(".").lower()

        DocumentService._validate_upload_metadata(
            extension=extension,
            file_size=file_size,
            mime_type=mime_type,
        )

        storage_key = (
            f"users/{user.uuid}/documents/{uuid.uuid4()}.{extension}"
        )

        try:
            with transaction.atomic():
                document = Document.objects.create(
                    user=user,
                    title=title or Path(original_filename).stem,
                    original_filename=original_filename,
                    storage_key=storage_key,
                    file_type=extension,
                    mime_type=mime_type,
                    file_size=file_size,
                    status=Document.Status.PENDING_UPLOAD,
                )

        except Exception:
            logger.exception(
                "Failed to create document upload record."
            )
            raise

        try:
            client = get_b2_client()

            upload_url = client.generate_presigned_url(
                ClientMethod="put_object",
                Params={
                    "Bucket": settings.B2_BUCKET_NAME,
                    "Key": storage_key,
                    "ContentType": mime_type,
                },
                ExpiresIn=settings.B2_UPLOAD_URL_EXPIRY,
                HttpMethod="PUT",
            )

        except (BotoCoreError, ClientError) as exc:
            logger.exception(
                "Failed to generate B2 upload URL."
            )

            document.delete()

            raise DocumentStorageException(
                "Unable to generate document upload URL."
            ) from exc

        return {
            "document": document,
            "upload_url": upload_url,
            "expires_in": settings.B2_UPLOAD_URL_EXPIRY,
            "method": "PUT",
            "headers": {
                "Content-Type": mime_type,
            },
        }

    @staticmethod
    def _validate_upload_metadata(
        *,
        extension: str,
        file_size: int,
        mime_type: str,
    ) -> None:

        allowed_extensions = (
            settings.DOCUMENT_ALLOWED_EXTENSIONS
        )

        if extension not in allowed_extensions:
            raise DocumentValidationException(
                "Unsupported file extension."
            )

        max_size = (
            settings.DOCUMENT_MAX_FILE_SIZE_MB * 1024 * 1024
        )

        if file_size <= 0 or file_size > max_size:
            raise DocumentValidationException(
                "Invalid file size."
            )

        expected_mime_type = mimetypes.guess_type(
            f"document.{extension}"
        )[0]

        if not expected_mime_type or mime_type != expected_mime_type:
            raise DocumentValidationException(
                "Invalid MIME type for the supplied file extension."
            )


    @staticmethod
    def confirm_upload(*, user, document_uuid: str) -> Document:
        document = Document.objects.filter(
            user=user,
            uuid=document_uuid,
        ).first()

        if not document:
            raise DocumentNotFoundException(
                "Document not found."
            )

        if document.status != Document.Status.PENDING_UPLOAD:
            raise DocumentValidationException(
                "Document is not awaiting upload confirmation."
            )

        client = get_b2_client()

        try:
            response = client.head_object(
                Bucket=settings.B2_BUCKET_NAME,
                Key=document.storage_key,
            )

        except ClientError as exc:
            error_code = exc.response.get(
                "Error", {}
            ).get("Code")

            if error_code in ("404", "NoSuchKey", "NotFound"):
                raise DocumentNotFoundException(
                    "Uploaded file was not found in storage."
                ) from exc

            logger.exception(
                "Failed to verify uploaded document in B2."
            )

            raise DocumentStorageException(
                "Unable to verify uploaded document."
            ) from exc

        except BotoCoreError as exc:
            logger.exception(
                "B2 connection failed during upload confirmation."
            )

            raise DocumentStorageException(
                "Unable to verify uploaded document."
            ) from exc

        actual_file_size = response.get("ContentLength")
        actual_mime_type = response.get("ContentType")

        if actual_file_size != document.file_size:
            raise DocumentValidationException(
                "Uploaded file size does not match the requested size."
            )

        if actual_mime_type != document.mime_type:
            raise DocumentValidationException(
                "Uploaded file MIME type does not match the requested type."
            )

        with transaction.atomic():
            document = Document.objects.select_for_update().get(
                pk=document.pk,
                user=user,
            )

            if document.status != Document.Status.PENDING_UPLOAD:
                raise DocumentValidationException(
                    "Document upload has already been confirmed or changed."
                )

            document.status = Document.Status.UPLOADED
            document.file_size = actual_file_size
            document.mime_type = actual_mime_type
            document.save(
                update_fields=[
                    "status",
                    "file_size",
                    "mime_type",
                    "updated_at",
                ]
            )

        return document


    @staticmethod
    def generate_download_url(*, document: Document) -> dict:
        if document.status not in (
            Document.Status.UPLOADED,
            Document.Status.READY,
        ):
            raise DocumentValidationException(
                "Document is not available for download."
            )

        client = get_b2_client()

        try:
            download_url = client.generate_presigned_url(
                ClientMethod="get_object",
                Params={
                    "Bucket": settings.B2_BUCKET_NAME,
                    "Key": document.storage_key,
                    "ResponseContentDisposition": (
                        f'attachment; filename="{document.original_filename}"'
                    ),
                    "ResponseContentType": document.mime_type,
                },
                ExpiresIn=settings.B2_DOWNLOAD_URL_EXPIRY,
                HttpMethod="GET",
            )

        except (BotoCoreError, ClientError) as exc:
            logger.exception(
                "Failed to generate document download URL."
            )

            raise DocumentStorageException(
                "Unable to generate document download URL."
            ) from exc

        return {
            "download_url": download_url,
            "expires_in": settings.B2_DOWNLOAD_URL_EXPIRY,
        }


    @staticmethod
    def get_document_content(*, document) -> bytes:
        if document.status not in [
            document.Status.UPLOADED,
            document.Status.PROCESSING,
        ]:
            raise DocumentValidationException(
                "Document is not available for processing."
            )

        client = get_b2_client()

        try:
            response = client.get_object(
                Bucket=settings.B2_BUCKET_NAME,
                Key=document.storage_key,
            )

            body = response["Body"]

            try:
                return body.read()
            finally:
                body.close()

        except (BotoCoreError, ClientError) as exc:
            raise DocumentStorageException(
                "Unable to retrieve document from storage."
            ) from exc


