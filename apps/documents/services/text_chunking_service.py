from apps.ai.tokenizers import TokenizerFactory
import os


class TextChunker:

    DEFAULT_CHUNK_SIZE = int(os.getenv("DEFAULT_CHUNK_SIZE", 1000))
    DEFAULT_CHUNK_OVERLAP = int(os.getenv("DEFAULT_CHUNK_OVERLAP", 100))

    def __init__(
        self,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    ):
        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive.")

        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be non-negative and smaller than chunk size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.tokenizer = TokenizerFactory.get_tokenizer()

    def chunk(self, text: str) -> list[dict]:
        if not text or not text.strip():
            return []

        tokens = self.tokenizer.encode(text)

        chunks = []
        start = 0
        chunk_index = 0

        while start < len(tokens):
            end = min(
                start + self.chunk_size,
                len(tokens),
            )

            chunk_tokens = tokens[start:end]

            chunks.append({
                "index": chunk_index,
                "text": self.tokenizer.decode(chunk_tokens),
                "token_count": len(chunk_tokens),
                "start_token": start,
                "end_token": end,
            })

            if end == len(tokens):
                break

            start = end - self.chunk_overlap
            chunk_index += 1

        return chunks
