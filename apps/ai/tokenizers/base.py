
from abc import ABC, abstractmethod


class BaseTokenizer(ABC):

    @abstractmethod
    def count_tokens(self, text: str, model: str | None = None) -> int:
        raise NotImplementedError

    @abstractmethod
    def encode(self, text: str) -> list[int]:
        pass

    @abstractmethod
    def decode(self, tokens: list[int]) -> str:
        pass
