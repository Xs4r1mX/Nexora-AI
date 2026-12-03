from rest_framework import status

from .base import AppException


class CredentialEncryptionException(AppException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "Failed to process stored credentials."