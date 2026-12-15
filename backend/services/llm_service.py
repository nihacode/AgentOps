# communicates with the actual AI model.



import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from the project root .env file
load_dotenv()

# Read the API key securely
api_key = (os.getenv("GEMINI_API_KEY") or "").strip()

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

# Initialize the Gemini client
client = genai.Client(api_key=api_key)


def generate_response(prompt: str):
    """
    Send a prompt to the LLM and return its response.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(max_output_tokens=150),
    )

    usage = response.usage_metadata

    return {
        "text": response.text,
        "input_tokens": usage.prompt_token_count if usage else None,
        "output_tokens": usage.candidates_token_count if usage else None,
    }
