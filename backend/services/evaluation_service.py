# Evaluate completed agent executions and retrieve saved evaluations.

import re
from datetime import datetime, timezone
from uuid import UUID, uuid4

from backend.database.database import SessionLocal
from backend.models.db_models import ExecutionDB, EvaluationDB
from backend.models.evaluation import EvaluationResponse
from backend.services.judge_service import evaluate_with_llm_judge


# Common words are excluded because they contribute little to keyword matching.
STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been",
    "to", "of", "in", "on", "at", "for", "and", "or", "but",
    "with", "by", "from", "as", "it", "this", "that", "these",
    "those", "i", "you", "we", "they", "he", "she", "my", "your",
    "our", "their", "me", "us", "do", "does", "did", "can",
    "could", "would", "should", "will", "what", "how", "why",
    "when", "where", "who", "which", "please", "give", "tell"
}


# Extract meaningful words from text for basic keyword comparison.
def extract_keywords(text: str) -> set[str]:
    words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    }


# Calculate basic task-response keyword overlap.
def calculate_relevance(task: str, result: str) -> float:
    task_keywords = extract_keywords(task)
    result_keywords = extract_keywords(result)

    if not result.strip():
        return 0.0

    if not task_keywords:
        return 5.0

    overlap = task_keywords.intersection(result_keywords)
    score = (len(overlap) / len(task_keywords)) * 10

    return round(min(score, 10.0), 2)


# Estimate completeness using response length and content availability.
def calculate_completeness(result: str) -> float:
    words = result.split()

    if not words:
        return 0.0

    word_count = len(words)

    if word_count < 5:
        return 2.0
    elif word_count < 15:
        return 4.0
    elif word_count < 40:
        return 6.0
    elif word_count < 100:
        return 8.0
    else:
        return 10.0


# Estimate clarity using sentence structure and average sentence length.
def calculate_clarity(result: str) -> float:
    words = result.split()

    if not words:
        return 0.0

    # Without sentence-ending punctuation, sentence boundaries are unclear.
    if not re.search(r"[.!?]", result):
        return 3.0

    sentences = [
        sentence.strip()
        for sentence in re.split(r"[.!?]+", result)
        if sentence.strip()
    ]

    if not sentences:
        return 3.0

    average_sentence_length = len(words) / len(sentences)

    if average_sentence_length <= 20:
        score = 10.0
    elif average_sentence_length <= 30:
        score = 8.0
    elif average_sentence_length <= 40:
        score = 6.0
    elif average_sentence_length <= 50:
        score = 4.0
    else:
        score = 2.0

    return round(score, 2)


# Evaluate an execution and persist its scores.
def evaluate_execution(execution_id: UUID) -> EvaluationResponse:
    db = SessionLocal()

    try:
        execution = (
            db.query(ExecutionDB)
            .filter(ExecutionDB.id == execution_id)
            .first()
        )

        if execution is None:
            raise ValueError("Execution not found.")

        if execution.status != "completed":
            raise ValueError(
                "Only completed executions can be evaluated."
            )

        task = execution.task or ""
        result = execution.result or ""

        relevance_score = calculate_relevance(task, result)
        completeness_score = calculate_completeness(result)
        clarity_score = calculate_clarity(result)

        overall_score = round(
            (
                relevance_score
                + completeness_score
                + clarity_score
            ) / 3,
            2
        )

        feedback = (
            "Evaluation completed using rule-based heuristics. "
            "Scores are preliminary estimates and do not represent "
            "a semantic assessment of response quality."
        )

        # Generate the UUID explicitly so it is available before database refresh.
        evaluation = EvaluationDB(
            id=uuid4(),
            execution_id=execution.id,
            relevance_score=relevance_score,
            completeness_score=completeness_score,
            clarity_score=clarity_score,
            overall_score=overall_score,
            feedback=feedback,
            evaluated_at=datetime.now(timezone.utc)
        )

        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)

        return EvaluationResponse.model_validate(evaluation)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# Retrieve all saved evaluations, newest first.
def get_all_evaluations() -> list[EvaluationResponse]:
    db = SessionLocal()

    try:
        evaluations = (
            db.query(EvaluationDB)
            .order_by(EvaluationDB.evaluated_at.desc())
            .all()
        )

        return [
            EvaluationResponse.model_validate(item)
            for item in evaluations
        ]

    finally:
        db.close()


# Retrieve one evaluation using its unique ID.
def get_evaluation_by_id(
    evaluation_id: UUID
) -> EvaluationResponse | None:
    db = SessionLocal()

    try:
        evaluation = (
            db.query(EvaluationDB)
            .filter(EvaluationDB.id == evaluation_id)
            .first()
        )

        if evaluation is None:
            return None

        return EvaluationResponse.model_validate(evaluation)

    finally:
        db.close()
        

# Evaluate an execution using the Gemini LLM judge and save the result.
def evaluate_execution_with_judge(
    execution_id: UUID
) -> EvaluationResponse:
    db = SessionLocal()

    try:
        execution = (
            db.query(ExecutionDB)
            .filter(ExecutionDB.id == execution_id)
            .first()
        )

        if execution is None:
            raise ValueError("Execution not found.")

        if execution.status != "completed":
            raise ValueError(
                "Only completed executions can be evaluated."
            )

        task = execution.task or ""
        result = execution.result or ""

        if not result.strip():
            raise ValueError("Execution has no result to evaluate.")

        # Ask Gemini to assess the response semantically.
        judge_result = evaluate_with_llm_judge(
            task=task,
            result=result
        )

        # Save the judge evaluation separately from rule-based results.
        feedback = (
            f"Relevance: {judge_result.relevance_reason}\n"
            f"Completeness: {judge_result.completeness_reason}\n"
            f"Clarity: {judge_result.clarity_reason}\n"
            f"Accuracy: {judge_result.accuracy_reason}\n"
            f"Overall: {judge_result.feedback}"
        )

        evaluation = EvaluationDB(
            id=uuid4(),
            execution_id=execution.id,
            relevance_score=judge_result.relevance_score,
            completeness_score=judge_result.completeness_score,
            clarity_score=judge_result.clarity_score,
            accuracy_score=judge_result.accuracy_score,
            overall_score=judge_result.overall_score,
            evaluation_method="llm_judge",
            feedback=feedback,
            evaluated_at=datetime.now(timezone.utc)
        )

        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)

        return EvaluationResponse.model_validate(evaluation)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

