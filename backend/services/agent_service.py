
# manages registered agents.


from uuid import uuid4
from datetime import datetime, timezone

from backend.models.agent import AgentCreate, AgentResponse


# Temporary in-memory storage
agents_db = {}


def register_agent(agent_data: AgentCreate) -> AgentResponse:

    # Generate a unique ID
    agent_id = uuid4()
    # UUIDs prevent us from relying on agent names, which might not be unique.

    # Create the agent record
    new_agent = AgentResponse(
        id=agent_id,
        name=agent_data.name,
        description=agent_data.description,
        agent_type=agent_data.agent_type,
        status="active",
        created_at=datetime.now(timezone.utc)
    )

    # Store the agent
    agents_db[agent_id] = new_agent

    return new_agent


def get_all_agents():
    return list(agents_db.values())
# It retrieves all registered agent records as a list.


def get_agent_by_id(agent_id):
    return agents_db.get(agent_id)
# It retrieves one agent using its unique ID. If the ID doesn't exist, it returns None.
