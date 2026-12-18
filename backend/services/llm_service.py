# Communicates with Gemini and records every LLM interaction.

import os
import time

from dotenv import load_dotenv
from google import genai

from backend.models.llm_event import LLMEvent
from backend.services.llm_monitoring_service import record_llm_event


# Load API credentials from the project .env file.
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from the .env file.")

# Initialize the Gemini client.
client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


# Send a prompt to Gemini and associate its event with an execution.
def generate_response(
    prompt: str,
    agent_id=None,
    execution_id=None
):
    start_time = time.perf_counter()

    try:
        # Send the prompt to the Gemini model.
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        # Measure how long Gemini took to respond.
        latency_ms = (time.perf_counter() - start_time) * 1000

        # Extract token usage when Gemini provides it.
        usage = response.usage_metadata
        input_tokens = usage.prompt_token_count or 0 if usage else 0
        output_tokens = usage.candidates_token_count or 0 if usage else 0

        # Create a successful monitoring event.
        event = LLMEvent(
            agent_id=agent_id,
            execution_id=execution_id,
            provider="gemini",
            model=MODEL_NAME,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
            status="success"
        )

        # Save the event in PostgreSQL.
        record_llm_event(event)

        return {
            "text": response.text,
            "event_id": event.id,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "latency_ms": round(latency_ms, 2)
        }

    except Exception as error:
        # Record failed requests too, so failures are observable.
        latency_ms = (time.perf_counter() - start_time) * 1000

        event = LLMEvent(
            agent_id=agent_id,
            execution_id=execution_id,
            provider="gemini",
            model=MODEL_NAME,
            input_tokens=0,
            output_tokens=0,
            latency_ms=latency_ms,
            status="failure",
            error_type=type(error).__name__,
            error_message=str(error)
        )

        record_llm_event(event)

        # Let the execution service handle the failed execution.
        raise
