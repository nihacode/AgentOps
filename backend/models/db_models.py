# Database models for agents, executions, LLM events, and evaluations.

import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    Float,
    DateTime,
    ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from backend.database.database import Base


# Store registered agents in the PostgreSQL database.
class AgentDB(Base):
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)
    agent_type = Column(String(50), nullable=False)
    status = Column(String(30), default="active")
    created_at = Column(DateTime(timezone=True), nullable=False)

    # Connect an agent to its executions.
    executions = relationship("ExecutionDB", back_populates="agent")


# Store individual agent executions.
class ExecutionDB(Base):
    __tablename__ = "executions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=False
    )
    task = Column(Text, nullable=False)
    status = Column(String(30), nullable=False)
    result = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Connect an execution to its agent, LLM events, and evaluations.
    agent = relationship("AgentDB", back_populates="executions")
    llm_events = relationship("LLMEventDB", back_populates="execution")
    evaluations = relationship("EvaluationDB", back_populates="execution")


# Store individual LLM requests and monitoring information.
class LLMEventDB(Base):
    __tablename__ = "llm_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_id = Column(
        UUID(as_uuid=True),
        ForeignKey("executions.id"),
        nullable=True
    )
    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("agents.id"),
        nullable=True
    )
    provider = Column(String(50), nullable=False)
    model = Column(String(100), nullable=False)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    latency_ms = Column(Float, default=0.0)
    status = Column(String(20), nullable=False)
    error_type = Column(String(100), nullable=True)
    error_message = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), nullable=False)

    # Connect an LLM event to its execution.
    execution = relationship("ExecutionDB", back_populates="llm_events")


# Store quality evaluation results for completed executions.
class EvaluationDB(Base):
    __tablename__ = "evaluations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_id = Column(
        UUID(as_uuid=True),
        ForeignKey("executions.id"),
        nullable=False
    )

    relevance_score = Column(Float, nullable=False)
    completeness_score = Column(Float, nullable=False)
    clarity_score = Column(Float, nullable=False)

    # New fields for LLM-as-a-Judge.
    accuracy_score = Column(Float, nullable=True)
    evaluation_method = Column(
        String(30),
        nullable=False,
        default="rule_based"
    )

    overall_score = Column(Float, nullable=False)

    feedback = Column(Text, nullable=True)
    evaluated_at = Column(DateTime(timezone=True), nullable=False)

    # Connect an evaluation to the execution it assesses.
    execution = relationship("ExecutionDB", back_populates="evaluations")
