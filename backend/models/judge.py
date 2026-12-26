from pydantic import BaseModel, Field

# ge = greater than or equal to (>=)
# le = less than or equal to (<=)

class JudgeResult(BaseModel):
    # Scores each evaluation dimension from 0 to 10.
    relevance_score: float = Field(ge=0, le=10)
    completeness_score: float = Field(ge=0, le=10)
    clarity_score: float = Field(ge=0, le=10)
    accuracy_score: float = Field(ge=0, le=10)

    # Overall quality score.
    overall_score: float = Field(ge=0, le=10)

    # Explanation behind each individual score.
    relevance_reason: str
    completeness_reason: str
    clarity_reason: str
    accuracy_reason: str

    # Final summary from the judge.
    feedback: str
