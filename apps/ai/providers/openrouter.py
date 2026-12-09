
from typing import Any, NoReturn

from django.conf import settings
from openrouter import OpenRouter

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


class OpenRouterProvider(BaseAIProvider):

    def __init__(self, client: OpenRouter | None = None) -> None:
        self.api_key = settings.OPENROUTER_API_KEY
        self.client = client

        if not self.api_key and self.client is None:
            raise AIProviderConfigurationException()

    def _get_client(self) -> OpenRouter:
        if self.client is None:
            if not self.api_key:
                raise AIProviderConfigurationException()

            self.client = OpenRouter(api_key=self.api_key)

        return self.client

    def generate(self, request: AIRequest) -> AIResponse:
        try:
            response = self._get_client().chat.send(
                **self._build_request_payload(request)
            )
            return self._normalize_response(response)

        except Exception as exc:
            self._raise_normalized_exception(exc)

    async def agenerate(self, request: AIRequest) -> AIResponse:
        try:
            response = await self._get_client().chat.send_async(
                **self._build_request_payload(request)
            )
            return self._normalize_response(response)

        except Exception as exc:
            self._raise_normalized_exception(exc)

    @staticmethod
    def _build_request_payload(request: AIRequest) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": request.model or settings.OPENROUTER_DEFAULT_MODEL,
            "messages": [
                {
                    "role": message.role,
                    "content": message.content,
                }
                for message in request.messages
            ],
            "stream": False,
        }

        if request.temperature is not None:
            payload["temperature"] = request.temperature

        if request.max_output_tokens is not None:
            payload["max_tokens"] = request.max_output_tokens

        if request.top_p is not None:
            payload["top_p"] = request.top_p

        if request.stop_sequences:
            payload["stop"] = request.stop_sequences

        if request.metadata:
            payload["metadata"] = request.metadata

        return payload

    @staticmethod
    def _read_field(data: Any, field: str, default: Any = None) -> Any:
        if isinstance(data, dict):
            return data.get(field, default)

        return getattr(data, field, default)

    @classmethod
    def _normalize_response(cls, response: Any) -> AIResponse:
        choices = cls._read_field(response, "choices", [])

        if not choices:
            raise AIProviderResponseException(
                "OpenRouter returned no completion choices."
            )

        choice = choices[0]
        message = cls._read_field(choice, "message")

        if message is None:
            raise AIProviderResponseException(
                "OpenRouter returned an invalid completion."
            )

        content = cls._read_field(message, "content")

        if not isinstance(content, str):
            raise AIProviderResponseException(
                "OpenRouter returned an unsupported response format."
            )

        usage_data = cls._read_field(response, "usage")

        usage = TokenUsage(
            input_tokens=cls._read_field(
                usage_data, "prompt_tokens", 0
            ) or 0,
            output_tokens=cls._read_field(
                usage_data, "completion_tokens", 0
            ) or 0,
            total_tokens=cls._read_field(
                usage_data, "total_tokens", 0
            ) or 0,
        )

        return AIResponse(
            content=content,
            provider="openrouter",
            model=cls._read_field(response, "model", "") or "",
            usage=usage,
            finish_reason=cls._read_field(choice, "finish_reason"),
            provider_response_id=cls._read_field(response, "id"),
        )

    @staticmethod
    def _raise_normalized_exception(exc: Exception) -> NoReturn:
        if isinstance(exc, AIProviderException):
            raise exc

        exception_name = type(exc).__name__.lower()
        status_code = getattr(exc, "status_code", None)

        if "timeout" in exception_name:
            raise AIProviderTimeoutException() from exc

        if "connection" in exception_name or "connecterror" in exception_name:
            raise AIProviderConnectionException() from exc

        if status_code in (401, 403):
            raise AIProviderAuthenticationException() from exc

        if status_code == 429:
            raise AIProviderRateLimitException() from exc

        if status_code in (408, 504):
            raise AIProviderTimeoutException() from exc

        if status_code is not None:
            raise AIProviderResponseException(
                f"OpenRouter returned HTTP {status_code}."
            ) from exc

        raise AIProviderException() from exc
