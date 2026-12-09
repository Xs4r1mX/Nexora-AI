from apps.ai.contracts import AIRequest, AIResponse
from apps.ai.providers import AIProviderFactory


class AIService:

    @staticmethod
    def generate(
        request: AIRequest,
        provider: str = "openai",
    ) -> AIResponse:
        ai_provider = AIProviderFactory.get_provider(provider)

        return ai_provider.generate(request)

    @staticmethod
    async def agenerate(
        request: AIRequest,
        provider: str = "openai",
    ) -> AIResponse:
        ai_provider = AIProviderFactory.get_provider(provider)

        return await ai_provider.agenerate(request)
