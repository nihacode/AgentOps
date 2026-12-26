from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# Define the evaluation data returned by AgentOps.
class EvaluationResponse(BaseModel):
    id: UUID
    execution_id: UUID

    relevance_score: float = Field(ge=0, le=10)
    completeness_score: float = Field(ge=0, le=10)
    clarity_score: float = Field(ge=0, le=10)
    overall_score: float = Field(ge=0, le=10)

    feedback: str | None = None
    evaluated_at: datetime

    model_config = {"from_attributes": True}