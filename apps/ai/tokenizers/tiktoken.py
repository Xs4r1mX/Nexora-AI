
import tiktoken

from apps.ai.tokenizers.base import BaseTokenizer


class TikTokenTokenizer(BaseTokenizer):

    def count_tokens(self, text: str, model: str | None = None) -> int:
        if not text:
            return 0

        try:
            encoding = tiktoken.encoding_for_model(model) if model else (
                tiktoken.get_encoding("cl100k_base")
            )
        except KeyError:
            # Fallback for models unknown to tiktoken.
            encoding = tiktoken.get_encoding("cl100k_base")

        return len(encoding.encode(text))
