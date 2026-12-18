
from dataclasses import dataclass, field


@dataclass(frozen=True)
class VectorRecord:
    id: str
    embedding: list[float]
    text: str
    metadata: dict = field(default_factory=dict)


@dataclass(frozen=True)
class VectorSearchResult:
    id: str
    text: str
    metadata: dict
    score: float
