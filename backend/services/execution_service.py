# Manages task executions using PostgreSQL.

from uuid import UUID
from datetime import datetime, timezone

from backend.models.execution import (
    ExecutionCreate,
    ExecutionResponse
)

from backend.models.db_models import ExecutionDB
from backend.database.database import SessionLocal

from backend.services.agent_service import get_agent_by_id


# Start an execution and permanently store its result in PostgreSQL.
def start_execution(
    agent_id: UUID,
    execution_data: ExecutionCreate
):
    # Check whether the agent exists in PostgreSQL.
    agent = get_agent_by_id(agent_id)

    if agent is None:
        return None

    db = SessionLocal()

    try:
        # Create a new execution record with queued status.
        execution = ExecutionDB(
            agent_id=agent_id,
            task=execution_data.task,
            status="queued",
            result=None,
            started_at=datetime.now(timezone.utc),
            completed_at=None
        )

        # Add the execution to the database session.
        db.add(execution)
        db.commit()
        db.refresh(execution)

        # Mark the execution as running.
        execution.status = "running"
        db.commit()

        # Simulate the agent processing the task.
        result = (
            f"{agent.name} successfully processed "
            f"the task: {execution_data.task}"
        )

        # Store the result and mark execution as completed.
        execution.result = result
        execution.status = "completed"
        execution.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(execution)

        # Return the execution as a Pydantic response.
        return ExecutionResponse(
            id=execution.id,
            agent_id=execution.agent_id,
            task=execution.task,
            status=execution.status,
            result=execution.result,
            started_at=execution.started_at,
            completed_at=execution.completed_at
        )

    except Exception as error:
        # Roll back any incomplete database transaction.
        db.rollback()
        raise error

    finally:
        # Always close the database session.
        db.close()


# Retrieve all executions from PostgreSQL.
def get_all_executions():
    db = SessionLocal()

    try:
        executions = db.query(ExecutionDB).all()

        return [
            ExecutionResponse(
                id=execution.id,
                agent_id=execution.agent_id,
                task=execution.task,
                status=execution.status,
                result=execution.result,
                started_at=execution.started_at,
                completed_at=execution.completed_at
            )
            for execution in executions
        ]

    finally:
        db.close()


# Retrieve one execution using its UUID.
def get_execution_by_id(execution_id: UUID):
    db = SessionLocal()

    try:
        execution = (
            db.query(ExecutionDB)
            .filter(ExecutionDB.id == execution_id)
            .first()
        )

        if execution is None:
            return None

        return ExecutionResponse(
            id=execution.id,
            agent_id=execution.agent_id,
            task=execution.task,
            status=execution.status,
            result=execution.result,
            started_at=execution.started_at,
            completed_at=execution.completed_at
        )

    finally:
        db.close()
