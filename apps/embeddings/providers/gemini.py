
from django.conf import settings
from google import genai
from google.genai import types

from apps.embeddings.contracts.embedding import (
    EmbeddingRequest,
    EmbeddingResponse,
)
from apps.embeddings.exceptions import (
    EmbeddingConfigurationException,
    EmbeddingProviderException,
    EmbeddingValidationException,
)
from apps.embeddings.providers.base import (
    BaseEmbeddingProvider,
)


class GeminiEmbeddingProvider(BaseEmbeddingProvider):

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise EmbeddingConfigurationException(
                "Gemini API key is not configured."
            )

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

    def embed(
        self,
        requests: list[EmbeddingRequest],
    ) -> list[EmbeddingResponse]:

        if not requests:
            raise EmbeddingValidationException(
                "At least one embedding request is required."
            )

        task_types = {
            request.task_type for request in requests
        }

        if len(task_types) != 1:
            raise EmbeddingValidationException(
                "All requests in a batch must use the same task type."
            )

        if any(
            not isinstance(request.text, str) or not request.text.strip()
            for request in requests
        ):
            raise EmbeddingValidationException(
                "All texts must be non-empty strings."
            )

        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(text=request.text)
                    ],
                )
                for request in requests
            ]

            response = self.client.models.embed_content(
                model=settings.GEMINI_EMBEDDING_MODEL,
                contents=contents,
                config=types.EmbedContentConfig(
                    task_type=requests[0].task_type,
                    output_dimensionality=settings.GEMINI_EMBEDDING_DIMENSIONS,
                ),
            )

            embeddings = response.embeddings or []

            if len(embeddings) != len(requests):
                raise EmbeddingProviderException(
                    "Embedding provider returned an unexpected number of embeddings."
                )

            results = []

            for item in embeddings:
                vector = item.values

                if not vector:
                    raise EmbeddingProviderException(
                        "Embedding provider returned an empty vector."
                    )

                results.append(
                    EmbeddingResponse(
                        embedding=list(vector),
                        model=settings.GEMINI_EMBEDDING_MODEL,
                        dimensions=len(vector),
                    )
                )

            return results

        except (EmbeddingProviderException, EmbeddingValidationException):
            raise

        except Exception as exc:
            raise EmbeddingProviderException(
                "Unable to generate embeddings using Gemini."
            ) from exc
