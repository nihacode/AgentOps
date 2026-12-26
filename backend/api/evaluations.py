# API endpoints for creating and retrieving execution evaluations.

from uuid import UUID

from fastapi import APIRouter, HTTPException

from backend.models.evaluation import EvaluationResponse
from backend.services.evaluation_service import (
    evaluate_execution,
    get_all_evaluations,
    get_evaluation_by_id,
    evaluate_execution_with_judge
)

from backend.services.evaluation_comparison_service import compare_evaluations

router = APIRouter(
    prefix="/evaluations",
    tags=["Evaluations"]
)


# Evaluate a completed execution and return its quality scores.
@router.post(
    "/executions/{execution_id}",
    response_model=EvaluationResponse
)
def create_evaluation(execution_id: UUID):
    try:
        return evaluate_execution(execution_id)

    except ValueError as error:
        message = str(error)

        if message == "Execution not found.":
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=400,
            detail=message
        )


# Retrieve all saved evaluations.
@router.get("/", response_model=list[EvaluationResponse])
def read_evaluations():
    return get_all_evaluations()


# Retrieve one evaluation by its ID.
@router.get("/{evaluation_id}", response_model=EvaluationResponse)
def read_evaluation(evaluation_id: UUID):
    evaluation = get_evaluation_by_id(evaluation_id)

    if evaluation is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluation not found."
        )

    return evaluation


# Run an AI-powered evaluation on a completed execution.
@router.post("/executions/{execution_id}/judge")
def evaluate_execution_using_judge(execution_id: UUID):
    try:
        return evaluate_execution_with_judge(execution_id)

    except ValueError as error:
        message = str(error)

        if message == "Execution not found.":
            raise HTTPException(status_code=404, detail=message)

        if message == "Only completed executions can be evaluated.":
            raise HTTPException(status_code=400, detail=message)

        if message == "Execution has no result to evaluate.":
            raise HTTPException(status_code=400, detail=message)

        raise HTTPException(status_code=400, detail=message)

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"LLM judge evaluation failed: {str(error)}"
        )
        

# Compare rule-based and LLM judge evaluations for an execution.
@router.get("/executions/{execution_id}/compare")
def compare_execution_evaluations(execution_id: UUID):
    result = compare_evaluations(execution_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "Both rule-based and LLM judge evaluations "
                "are required for comparison."
            )
        )

    return result


