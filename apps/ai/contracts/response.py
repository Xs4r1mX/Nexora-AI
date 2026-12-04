
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class TokenUsage:
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0


@dataclass(frozen=True, slots=True)
class AIResponse:
    content: str

    provider: str
    model: str

    usage: TokenUsage = field(default_factory=TokenUsage)

    finish_reason: str | None = None

    provider_response_id: str | None = None

    metadata: dict[str, Any] = field(default_factory=dict)
