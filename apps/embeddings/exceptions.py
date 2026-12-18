from common.exceptions import AppException
from rest_framework import status


class EmbeddingException(AppException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_message = "Embedding operation failed."


class EmbeddingConfigurationException(EmbeddingException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Embedding provider configuration is invalid."


class EmbeddingProviderException(EmbeddingException):
    status_code = status.HTTP_502_BAD_GATEWAY
    default_message = "Embedding provider request failed."


class EmbeddingValidationException(EmbeddingException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Invalid embedding request."