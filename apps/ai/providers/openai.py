
from typing import Any, NoReturn

from django.conf import settings

from openai import (
    APIConnectionError,
    APIError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from apps.ai.contracts import AIRequest, AIResponse, TokenUsage
from common.exceptions import (
    AIProviderAuthenticationException,
    AIProviderConfigurationException,
    AIProviderConnectionException,
    AIProviderException,
    AIProviderRateLimitException,
    AIProviderResponseException,
    AIProviderTimeoutException,
)
from apps.ai.providers.base import BaseAIProvider


class OpenAIProvider(BaseAIProvider):

    def __init__(
        self,
        client: OpenAI | None = None,
        async_client: AsyncOpenAI | None = None,
    ) -> None:
        self.api_key = settings.OPENAI_API_KEY
        self.client = client
        self.async_client = async_client

        if not self.api_key and not client and not async_client:
            raise AIProviderConfigurationException()

    def _get_sync_client(self) -> OpenAI:
        if self.client is None:
            if not self.api_key:
                raise AIProviderConfigurationException()

            self.client = OpenAI(
                api_key=self.api_key,
                timeout=settings.OPENAI_TIMEOUT,
                max_retries=settings.OPENAI_MAX_RETRIES,
            )

        return self.client

    def _get_async_client(self) -> AsyncOpenAI:
        if self.async_client is None:
            if not self.api_key:
                raise AIProviderConfigurationException()

            self.async_client = AsyncOpenAI(
                api_key=self.api_key,
                timeout=settings.OPENAI_TIMEOUT,
                max_retries=settings.OPENAI_MAX_RETRIES,
            )

        return self.async_client

    def generate(self, request: AIRequest) -> AIResponse:
        try:
            response = self._get_sync_client().responses.create(
                **self._build_request_payload(request)
            )

            return self._normalize_response(response)

        except Exception as exc:
            self._raise_normalized_exception(exc)

    async def agenerate(self, request: AIRequest) -> AIResponse:
        try:
            response = await self._get_async_client().responses.create(
                **self._build_request_payload(request)
            )

            return self._normalize_response(response)

        except Exception as exc:
            self._raise_normalized_exception(exc)

    @staticmethod
    def _build_request_payload(
        request: AIRequest,
    ) -> dict[str, Any]:
        model = request.model or settings.OPENAI_DEFAULT_MODEL

        payload: dict[str, Any] = {
            "model": model,
            "input": [
                {
                    "role": message.role,
                    "content": message.content,
                }
                for message in request.messages
            ],
        }

        if request.temperature is not None:
            payload["temperature"] = request.temperature

        if request.max_output_tokens is not None:
            payload["max_output_tokens"] = request.max_output_tokens

        if request.top_p is not None:
            payload["top_p"] = request.top_p

        return payload

    @staticmethod
    def _normalize_response(response: Any) -> AIResponse:
        if response.status == "failed":
            error_message = (
                response.error.message
                if response.error
                else "OpenAI generation failed."
            )

            raise AIProviderResponseException(error_message)

        usage_data = response.usage

        usage = TokenUsage(
            input_tokens=usage_data.input_tokens if usage_data else 0,
            output_tokens=usage_data.output_tokens if usage_data else 0,
            total_tokens=usage_data.total_tokens if usage_data else 0,
        )

        finish_reason = "stop"

        if response.status == "incomplete":
            finish_reason = (
                response.incomplete_details.reason
                if response.incomplete_details
                else "incomplete"
            )

        return AIResponse(
            content=response.output_text or "",
            provider="openai",
            model=response.model,
            usage=usage,
            finish_reason=finish_reason,
            provider_response_id=response.id,
        )

    @staticmethod
    def _raise_normalized_exception(exc: Exception) -> NoReturn:

        # Preserve already normalized application exceptions.
        if isinstance(exc, AIProviderException):
            raise exc

        if isinstance(exc, AuthenticationError):
            raise AIProviderAuthenticationException() from exc

        if isinstance(exc, RateLimitError):
            raise AIProviderRateLimitException() from exc

        if isinstance(exc, APITimeoutError):
            raise AIProviderTimeoutException() from exc

        if isinstance(exc, APIConnectionError):
            raise AIProviderConnectionException() from exc

        if isinstance(exc, APIStatusError):
            raise AIProviderResponseException(
                f"OpenAI returned HTTP {exc.status_code}."
            ) from exc

        if isinstance(exc, APIError):
            raise AIProviderResponseException() from exc

        # Don't disguise unexpected programming errors.
        raise exc
