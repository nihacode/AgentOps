# GET	/llm-events/	        Retrieve all LLM events
# GET	/llm-events/{event_id}	Retrieve a specific event

# Import the request model for receiving prompts.
from backend.models.llm_request import LLMRequest

# Import the existing Gemini service.
from backend.services.llm_service import generate_response

# Import the service that calculates LLM analytics.
from backend.services.analytics_service import get_llm_analytics

from fastapi import APIRouter, HTTPException
from google.genai.errors import APIError
from uuid import UUID

from backend.models.llm_event import LLMEvent
from backend.services.llm_monitoring_service import (
    get_all_llm_events,
    get_llm_event_by_id
)

# Group all LLM monitoring endpoints under one API router.
router = APIRouter(
    prefix="/llm-events",
    tags=["LLM Monitoring"]
)


# Retrieve every recorded LLM event.
@router.get("/", response_model=list[LLMEvent])
def list_llm_events():
    return get_all_llm_events()


# Expose aggregate LLM performance metrics through an API.
@router.get("/analytics")
def retrieve_llm_analytics():
    return get_llm_analytics()


# Generate one LLM response and record its monitoring event.
@router.post("/test-request")
def create_test_llm_event(request: LLMRequest):
    try:
        result = generate_response(request.prompt)
        return result
    except APIError as error:
        status_code = error.code if error.code in (429, 503) else 502
        raise HTTPException(
            status_code=status_code,
            detail=f"LLM provider error ({error.code}): {error.message or str(error)}"
        )


# Retrieve one event using its unique UUID.
@router.get("/{event_id}", response_model=LLMEvent)
def retrieve_llm_event(event_id: UUID):

    event = get_llm_event_by_id(event_id)

    # Return HTTP 404 when the requested event does not exist.
    if event is None:
        raise HTTPException(
            status_code=404,
            detail="LLM event not found"
        )

    return event
