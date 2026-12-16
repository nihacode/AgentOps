# automatically record an event whenever Gemini responds.

import os
import time

from dotenv import load_dotenv
from google import genai

from backend.models.llm_event import LLMEvent
from backend.services.llm_monitoring_service import record_llm_event


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_response(
    prompt: str,
    agent_id=None,
    execution_id=None
):
    """
    Generate an LLM response and automatically
    record its observability event.
    """
    
    # Latency measurement
    start_time = time.perf_counter()

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        
        # This measures how long the model request took in milliseconds.
        latency_ms = (time.perf_counter() - start_time) * 1000
        
        # usage = response.usage_metadata
        usage = response.usage_metadata

        event = LLMEvent(
            agent_id=agent_id,
            execution_id=execution_id,
            provider="gemini",
            model=MODEL_NAME,
            input_tokens=usage.prompt_token_count or 0,
            output_tokens=usage.candidates_token_count or 0,
            latency_ms=round(latency_ms, 2),
            status="success"
        )

        record_llm_event(event)

        return {
            "text": response.text,
            "event_id": str(event.id),
            "input_tokens": event.input_tokens,
            "output_tokens": event.output_tokens,
            "latency_ms": event.latency_ms
        }
    # Failure monitoring
    except Exception as error:

        latency_ms = (time.perf_counter() - start_time) * 1000

        event = LLMEvent(
            agent_id=agent_id,
            execution_id=execution_id,
            provider="gemini",
            model=MODEL_NAME,
            latency_ms=round(latency_ms, 2),
            status="failure",
            error_type=type(error).__name__,
            error_message=str(error)[:500]
        )

        record_llm_event(event)

        raise
