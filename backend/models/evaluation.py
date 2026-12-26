from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class EvaluationResponse(BaseModel):
    id: UUID
    execution_id: UUID

    relevance_score: float
    completeness_score: float
    clarity_score: float
    accuracy_score: float | None = None
    overall_score: float

    evaluation_method: str
    feedback: str | None = None
    evaluated_at: datetime

    model_config = ConfigDict(from_attributes=True)
