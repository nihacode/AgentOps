
"""
AGENT EXECUTION LIFECYCLE

1. QUEUED
   - A task has been submitted.
   - The execution is waiting to start.

2. RUNNING
   - The assigned AI agent is processing the task.
   - Execution monitoring begins.

3. COMPLETED
   - The agent successfully finishes the task.
   - The execution result is stored.
   - Completion timestamp is recorded.

4. FAILED
   - The agent encounters an error.
   - The failure information is recorded.
   - The execution is marked as failed.

Lifecycle:
QUEUED -> RUNNING -> COMPLETED
                    -> FAILED
Note:
An execution can belong to an existing registered agent.
One agent can have multiple executions.
"""

from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Literal, Optional

# task submitted by the user.
class ExecutionCreate(BaseModel):
    task: str


class ExecutionResponse(BaseModel):
    id: UUID
    agent_id: UUID
    task: str
    # restricts the status to these four allowed values.
    status: Literal[
        "queued",
        "running",
        "completed",
        "failed"
    ]
    # result can initially be empty.
    result: Optional[str] = None
    
    # timestamps
    started_at: datetime
    completed_at: Optional[datetime] = None
