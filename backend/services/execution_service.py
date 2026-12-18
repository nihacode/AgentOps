# Manages task executions using PostgreSQL and Gemini.

from uuid import UUID
from datetime import datetime, timezone

from backend.models.execution import (
    ExecutionCreate,
    ExecutionResponse
)

from backend.models.db_models import ExecutionDB
from backend.database.database import SessionLocal

from backend.services.agent_service import get_agent_by_id
from backend.services.llm_service import generate_response


# Start an execution and process its task using Gemini.
def start_execution(
    agent_id: UUID,
    execution_data: ExecutionCreate
):
    # Verify that the requested agent exists.
    agent = get_agent_by_id(agent_id)

    if agent is None:
        return None

    db = SessionLocal()

    try:
        # Create and save the execution before calling Gemini.
        execution = ExecutionDB(
            agent_id=agent_id,
            task=execution_data.task,
            status="queued",
            result=None,
            started_at=datetime.now(timezone.utc),
            completed_at=None
        )

        db.add(execution)
        db.commit()
        db.refresh(execution)

        # Mark the execution as running.
        execution.status = "running"
        db.commit()

        # Send the task to Gemini and link its event to this execution.
        llm_result = generate_response(
            prompt=execution_data.task,
            agent_id=agent_id,
            execution_id=execution.id
        )

        # Save Gemini's response as the execution result.
        execution.result = llm_result["text"]
        execution.status = "completed"
        execution.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(execution)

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
        # Roll back any unfinished database changes.
        db.rollback()

        # Mark the already-created execution as failed.
        if "execution" in locals():
            execution = (
                db.query(ExecutionDB)
                .filter(ExecutionDB.id == execution.id)
                .first()
            )

            if execution is not None:
                execution.status = "failed"
                execution.result = str(error)
                execution.completed_at = datetime.now(timezone.utc)
                db.commit()

        raise

    finally:
        # Close the database session.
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
