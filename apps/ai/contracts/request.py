from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class AIMessage:
    role: str
    content: str


@dataclass(frozen=True, slots=True)
class AIRequest:
    messages: list[AIMessage]

    model: str | None = None

    temperature: float | None = None
    max_output_tokens: int | None = None
    top_p: float | None = None

    stop_sequences: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)
