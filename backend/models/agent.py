
from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID


class AgentCreate(BaseModel):
    # Represents the request body a client sends when creating a new agent:
    name: str = Field(min_length=3, max_length=50)
    description: str
    agent_type: str


class AgentResponse(BaseModel):
    # Represents the response body the API returns to the client after creating or fetching an agent. It includes the three fields from AgentCreate plus three server-managed fields:
    id: UUID
    name: str
    description: str
    agent_type: str
    status: str
    created_at: datetime

# Splitting input (AgentCreate) and output (AgentResponse) keeps clients from supplying or overwriting server-controlled fields like id, status, and created_at, while still giving FastAPI clear schemas for validation and auto-generated /docs.

# MODELS WORK:-
# 1. User registers an agent
# Sends agent information

# 2. AgentCreate model
# Validates incoming data

# 3. Service
# Creates and registers the agent

# 4. AgentResponse model
# Structures the response sent back to the user


# Component	        Responsibility
# Pydantic model	Is the incoming data valid?
# Service	        What should our application do with valid data?
# Database	        Where should the data be permanently stored?


# Type	                    Meaning	                            Example
# Data model	            Defines the structure of data	    Pydantic AgentCreate
# Machine learning model	Learns patterns from data	        BERT
# Language model	        Generates or understands language	GPT


