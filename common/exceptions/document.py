from rest_framework import status

from .base import AppException

class DocumentException(AppException):
    """Base exception for document-related failures."""

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "Document operation failed."

class DocumentConfigurationException(DocumentException):
    """Invalid or missing provider configuration."""

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "Invalid or missing document configuration."


class DocumentValidationException(DocumentException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Document validation failed."

class DocumentNotFoundException(DocumentException):
    status_code = status.HTTP_404_NOT_FOUND
    default_message = "Document not found."


class DocumentStorageException(DocumentException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_message = "Document storage operation failed."