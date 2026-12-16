from pydantic import BaseModel, Field

# Define the prompt received by the LLM test endpoint.
class LLMRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=500)