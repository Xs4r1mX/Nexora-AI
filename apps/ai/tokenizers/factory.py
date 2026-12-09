
from apps.ai.tokenizers import BaseTokenizer
from apps.ai.tokenizers import TikTokenTokenizer


class TokenizerFactory:

    _tokenizers: dict[str, type[BaseTokenizer]] = {
        "tiktoken": TikTokenTokenizer,
    }

    @classmethod
    def register_tokenizer(
        cls,
        name: str,
        tokenizer_class: type[BaseTokenizer],
    ) -> None:
        if not name or not name.strip():
            raise ValueError("Tokenizer name cannot be empty.")

        if not issubclass(tokenizer_class, BaseTokenizer):
            raise TypeError("Tokenizer must inherit from BaseTokenizer.")

        cls._tokenizers[name.strip().lower()] = tokenizer_class

    @classmethod
    def get_tokenizer(cls, name: str = "tiktoken") -> BaseTokenizer:
        tokenizer_class = cls._tokenizers.get(name.strip().lower())

        if tokenizer_class is None:
            raise ValueError(f"Unsupported tokenizer: {name}")

        return tokenizer_class()
