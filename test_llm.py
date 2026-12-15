
from backend.services.llm_service import generate_response

print("Testing AgentOps LLM connection...")

result = generate_response(
    "In two short sentences, explain what an AI agent is."
)

print("\nAI RESPONSE:")
print(result["text"])

print("\nTOKEN USAGE:")
print("Input tokens:", result["input_tokens"])
print("Output tokens:", result["output_tokens"])
