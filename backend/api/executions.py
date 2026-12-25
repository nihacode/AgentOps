
# POST	/agents/{agent_id}/executions	Start an execution
# GET	/executions	                    List all executions
# GET	/executions/{execution_id}	    Retrieve one execution


from fastapi import APIRouter, HTTPException
from google.genai.errors import APIError
from uuid import UUID

from backend.models.execution import (
    ExecutionCreate,
    ExecutionResponse
)

from backend.services.execution_service import (
    start_execution,
    get_all_executions,
    get_execution_by_id
)


router = APIRouter(tags=["Executions"])


# Start an execution for a registered agent
@router.post(
    "/agents/{agent_id}/executions",
    response_model=ExecutionResponse
)
def create_execution(
    agent_id: UUID,
    execution_data: ExecutionCreate
):
    try:
        execution = start_execution(agent_id, execution_data)
    except APIError as error:
        status_code = error.code if error.code in (429, 503) else 502
        raise HTTPException(
            status_code=status_code,
            detail=f"LLM provider error ({error.code}): {error.message or str(error)}"
        )

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    return execution


# Retrieve all executions
@router.get(
    "/executions",
    response_model=list[ExecutionResponse]
)
def list_executions():
    return get_all_executions()


# Retrieve one execution
@router.get(
    "/executions/{execution_id}",
    response_model=ExecutionResponse
)
def retrieve_execution(execution_id: UUID):

    execution = get_execution_by_id(execution_id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found"
        )

    return execution
