
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime, timezone
from uuid import UUID, uuid4


class LLMEvent(BaseModel):

    # Unique identifier for each LLM request
    id: UUID = Field(default_factory=uuid4)

    # Links the event to an agent execution
    execution_id: Optional[UUID] = None

    # Identifies the agent making the request
    agent_id: Optional[UUID] = None

    # LLM provider and model information
    provider: str
    model: str

    # Token consumption
    input_tokens: int = 0
    output_tokens: int = 0

    # Request performance
    latency_ms: float = 0.0

    # Request outcome
    status: Literal["success", "failure"]

    # Error information, if applicable
    error_type: Optional[str] = None
    error_message: Optional[str] = None

    # Event creation time
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
