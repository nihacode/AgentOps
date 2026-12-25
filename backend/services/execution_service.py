
# Manages task executions using PostgreSQL, Gemini and OpenTelemetry.

from uuid import UUID
from datetime import datetime, timezone

from opentelemetry.trace import Status, StatusCode

from backend.models.execution import (
    ExecutionCreate,
    ExecutionResponse
)

from backend.models.db_models import ExecutionDB
from backend.database.database import SessionLocal

from backend.services.agent_service import get_agent_by_id
from backend.services.llm_service import generate_response
from backend.services.tracing_service import tracer


# Start and trace an agent execution.
def start_execution(
    agent_id: UUID,
    execution_data: ExecutionCreate
):

    # Create a parent span for the complete execution.
    with tracer.start_as_current_span("agent.execute") as span:

        span.set_attribute("agent.id", str(agent_id))
        span.set_attribute("execution.task_length", len(execution_data.task))

        # Verify that the agent exists.
        agent = get_agent_by_id(agent_id)

        if agent is None:
            span.set_attribute("execution.status", "agent_not_found")
            return None

        db = SessionLocal()
        execution = None

        try:
            # Create a new execution record.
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

            span.set_attribute(
                "execution.id", str(execution.id)
            )

            # Mark the execution as running.
            execution.status = "running"
            db.commit()

            # Call Gemini. Its span becomes a child of this span.
            llm_result = generate_response(
                prompt=execution_data.task,
                agent_id=agent_id,
                execution_id=execution.id
            )

            # Save Gemini's response.
            execution.result = llm_result["text"]
            execution.status = "completed"
            execution.completed_at = datetime.now(timezone.utc)

            db.commit()
            db.refresh(execution)

            span.set_attribute("execution.status", "completed")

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
            # Mark the parent execution span as failed.
            span.set_status(
                Status(StatusCode.ERROR, str(error))
            )
            span.record_exception(error)
            span.set_attribute("execution.status", "failed")

            # Roll back unfinished database changes.
            db.rollback()

            # Persist the failed execution status.
            if execution is not None:
                failed_execution = (
                    db.query(ExecutionDB)
                    .filter(ExecutionDB.id == execution.id)
                    .first()
                )

                if failed_execution is not None:
                    failed_execution.status = "failed"
                    failed_execution.result = str(error)
                    failed_execution.completed_at = datetime.now(timezone.utc)
                    db.commit()

            raise

        finally:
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
