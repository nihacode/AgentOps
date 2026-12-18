# - record_llm_event() — save an LLM event.
# - get_all_llm_events() — retrieve all events.
# - get_llm_event_by_id() — retrieve one event.

# Manages LLM monitoring records using PostgreSQL.

from backend.models.llm_event import LLMEvent
from backend.models.db_models import LLMEventDB
from backend.database.database import SessionLocal


# Convert a database record into the existing Pydantic event model.
def convert_to_llm_event(db_event):
    return LLMEvent(
        id=db_event.id,
        execution_id=db_event.execution_id,
        agent_id=db_event.agent_id,
        provider=db_event.provider,
        model=db_event.model,
        input_tokens=db_event.input_tokens,
        output_tokens=db_event.output_tokens,
        latency_ms=db_event.latency_ms,
        status=db_event.status,
        error_type=db_event.error_type,
        error_message=db_event.error_message,
        timestamp=db_event.timestamp
    )


# Store an LLM interaction event permanently in PostgreSQL.
def record_llm_event(event: LLMEvent):
    db = SessionLocal()

    try:
        db_event = LLMEventDB(
            id=event.id,
            execution_id=event.execution_id,
            agent_id=event.agent_id,
            provider=event.provider,
            model=event.model,
            input_tokens=event.input_tokens,
            output_tokens=event.output_tokens,
            latency_ms=event.latency_ms,
            status=event.status,
            error_type=event.error_type,
            error_message=event.error_message,
            timestamp=event.timestamp
        )

        db.add(db_event)
        db.commit()
        db.refresh(db_event)

        return convert_to_llm_event(db_event)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# Retrieve all recorded LLM events from PostgreSQL.
def get_all_llm_events():
    db = SessionLocal()

    try:
        events = db.query(LLMEventDB).all()

        return [
            convert_to_llm_event(event)
            for event in events
        ]

    finally:
        db.close()


# Retrieve an individual LLM event using its UUID.
def get_llm_event_by_id(event_id):
    db = SessionLocal()

    try:
        event = (
            db.query(LLMEventDB)
            .filter(LLMEventDB.id == event_id)
            .first()
        )

        if event is None:
            return None

        return convert_to_llm_event(event)

    finally:
        db.close()
