
from common.exceptions import AppException
from rest_framework import status


class VectorStoreException(AppException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "Vector storage operation failed."


class VectorStoreConfigurationException(VectorStoreException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Vector store configuration is invalid."


class VectorStoreValidationException(VectorStoreException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Invalid vector store request."
