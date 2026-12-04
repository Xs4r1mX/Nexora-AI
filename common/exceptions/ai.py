from rest_framework import status

from .base import AppException


class AIProviderException(AppException):
    """Base exception for AI provider failures."""

    status_code = status.HTTP_502_BAD_GATEWAY
    default_message = "AI provider request failed."


class AIProviderConfigurationException(AIProviderException):
    """Invalid or missing provider configuration."""

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "Invalid or missing AI provider configuration."


class AIProviderAuthenticationException(AIProviderException):
    """Provider authentication failed."""

    status_code = status.HTTP_502_BAD_GATEWAY
    default_message = "AI provider authentication failed."


class AIProviderRateLimitException(AIProviderException):
    """Provider rate limit was exceeded."""

    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_message = "AI provider rate limit exceeded."


class AIProviderTimeoutException(AIProviderException):
    """Provider request timed out."""

    status_code = status.HTTP_504_GATEWAY_TIMEOUT
    default_message = "AI provider request timed out."


class AIProviderConnectionException(AIProviderException):
    """Could not connect to the provider."""

    status_code = status.HTTP_502_BAD_GATEWAY
    default_message = "Could not connect to the AI provider."


class AIProviderResponseException(AIProviderException):
    """Provider returned an unusable response."""

    status_code = status.HTTP_502_BAD_GATEWAY
    default_message = "AI provider returned an invalid response."