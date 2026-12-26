from uuid import UUID

from backend.database.database import SessionLocal
from backend.models.db_models import EvaluationDB


SCORE_FIELDS = [
    "relevance_score",
    "completeness_score",
    "clarity_score",
    "overall_score",
]


def compare_evaluations(execution_id: UUID) -> dict | None:
    db = SessionLocal()

    try:
        evaluations = (
            db.query(EvaluationDB)
            .filter(EvaluationDB.execution_id == execution_id)
            .order_by(EvaluationDB.evaluated_at.desc())
            .all()
        )

        # Find the latest evaluation from each method.
        rule_based = next(
            (
                item for item in evaluations
                if item.evaluation_method == "rule_based"
            ),
            None
        )

        llm_judge = next(
            (
                item for item in evaluations
                if item.evaluation_method == "llm_judge"
            ),
            None
        )

        if rule_based is None or llm_judge is None:
            return None

        # Calculate the difference between both evaluation methods.
        differences = {}

        for field in SCORE_FIELDS:
            rule_score = getattr(rule_based, field)
            judge_score = getattr(llm_judge, field)

            differences[field] = round(
                judge_score - rule_score,
                2
            )

        return {
            "execution_id": execution_id,
            "rule_based_evaluation_id": rule_based.id,
            "llm_judge_evaluation_id": llm_judge.id,
            "rule_based_scores": {
                field: getattr(rule_based, field)
                for field in SCORE_FIELDS
            },
            "llm_judge_scores": {
                field: getattr(llm_judge, field)
                for field in SCORE_FIELDS
            },
            "score_differences": differences,
        }

    finally:
        db.close()
