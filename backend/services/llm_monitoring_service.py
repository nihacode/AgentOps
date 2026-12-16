# Why are we using a separate service?
# Because we follow a layered architecture:
# - llm_event.py defines the data structure.
# - llm_monitoring_service.py manages monitoring records.
# - llm_service.py communicates with the LLM provider.

from backend.models.llm_event import LLMEvent


# Temporary in-memory monitoring store
llm_events = []


def record_llm_event(event: LLMEvent):
    """
    Store an LLM interaction event.
    """
    llm_events.append(event)

    return event


def get_all_llm_events():
    """
    Retrieve all recorded LLM events.
    """
    return llm_events


def get_llm_event_by_id(event_id):
    """
    Retrieve an individual LLM event.
    """
    for event in llm_events:
        if event.id == event_id:
            return event

    return None
