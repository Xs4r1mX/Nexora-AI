from dataclasses import dataclass


@dataclass(frozen=True)
class EmbeddingRequest:
    text: str
    task_type: str = "RETRIEVAL_DOCUMENT"


@dataclass(frozen=True)
class EmbeddingResponse:
    embedding: list[float]
    model: str
    dimensions: int