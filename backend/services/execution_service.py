# manages task executions.


from uuid import uuid4, UUID
from datetime import datetime, timezone

from backend.models.execution import (
    ExecutionCreate,
    ExecutionResponse
)

from backend.services.agent_service import get_agent_by_id


# Temporary execution storage
executions_db = {}


def start_execution(
    agent_id: UUID,
    execution_data: ExecutionCreate
):

    # Step 1: Check whether the agent exists
    agent = get_agent_by_id(agent_id)

    if agent is None:
        return None

    # Step 2: Create a new execution
    execution = ExecutionResponse(
        id=uuid4(),
        agent_id=agent_id,
        task=execution_data.task,
        status="queued",
        result=None,
        started_at=datetime.now(timezone.utc),
        completed_at=None
    )

    # Store the execution
    executions_db[execution.id] = execution

    try:
        # Step 3: Mark execution as running
        execution.status = "running"

        # Step 4: Simulate agent task processing
        result = (
            f"{agent.name} successfully processed "
            f"the task: {execution_data.task}"
        )

        # Step 5: Store the result
        execution.result = result

        # Step 6: Mark execution as completed
        execution.status = "completed"
        execution.completed_at = datetime.now(timezone.utc)

    except Exception as error:

        execution.status = "failed"
        execution.result = str(error)
        execution.completed_at = datetime.now(timezone.utc)

    return execution


def get_all_executions():
    return list(executions_db.values())


def get_execution_by_id(execution_id: UUID):
    return executions_db.get(execution_id)
