
from abc import ABC, abstractmethod

from apps.ai.contracts import AIRequest, AIResponse


class BaseAIProvider(ABC):

    @abstractmethod
    def generate(self, request: AIRequest) -> AIResponse:
        """
        Generate a response synchronously.
        """
        raise NotImplementedError

    @abstractmethod
    async def agenerate(self, request: AIRequest) -> AIResponse:
        """
        Generate a response asynchronously.
        """
        raise NotImplementedError
