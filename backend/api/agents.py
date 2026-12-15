# HTTP method	Endpoint	        What it does
# POST	        /agents	            Register a new agent
# GET	       /agents	            Retrieve all agents
# GET	      /agents/{agent_id}	Retrieve one agent


from fastapi import APIRouter, HTTPException
from uuid import UUID

from backend.models.agent import AgentCreate, AgentResponse
from backend.services.agent_service import (
    register_agent,
    get_all_agents,
    get_agent_by_id
)

router = APIRouter(
    prefix="/agents",
    tags=["Agents"]
)


# Register a new agent
@router.post("/", response_model=AgentResponse)
def create_agent(agent_data: AgentCreate):
    return register_agent(agent_data)


# Retrieve all agents
@router.get("/", response_model=list[AgentResponse])
def list_agents():
    return get_all_agents()


# Retrieve one agent using its ID
@router.get("/{agent_id}", response_model=AgentResponse)
def retrieve_agent(agent_id: UUID):

    agent = get_agent_by_id(agent_id)

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    return agent
