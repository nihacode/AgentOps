# manages registered agents.

from datetime import datetime, timezone

from backend.models.agent import AgentCreate, AgentResponse
from backend.models.db_models import AgentDB
from backend.database.database import SessionLocal


# Register a new agent and permanently store it in PostgreSQL.
def register_agent(agent_data: AgentCreate) -> AgentResponse:

    # Open a database session.
    db = SessionLocal()

    try:
        # Create a database record using the incoming agent data.
        new_agent = AgentDB(
            name=agent_data.name,
            description=agent_data.description,
            agent_type=agent_data.agent_type,
            status="active",
            created_at=datetime.now(timezone.utc)
        )

        # Add the agent record to the database session.
        db.add(new_agent)

        # Commit the transaction to save the record permanently.
        db.commit()

        # Refresh the object to retrieve database-generated values.
        db.refresh(new_agent)

        # Convert the database model into the existing API response model.
        return AgentResponse(
            id=new_agent.id,
            name=new_agent.name,
            description=new_agent.description,
            agent_type=new_agent.agent_type,
            status=new_agent.status,
            created_at=new_agent.created_at
        )

    except Exception:
        # Undo the transaction if something goes wrong.
        db.rollback()
        raise

    finally:
        # Close the database session.
        db.close()


# Retrieve all registered agents from PostgreSQL.
def get_all_agents():

    # Open a database session.
    db = SessionLocal()

    try:
        # Query all agent records.
        agents = db.query(AgentDB).all()

        # Convert database records into API response objects.
        return [
            AgentResponse(
                id=agent.id,
                name=agent.name,
                description=agent.description,
                agent_type=agent.agent_type,
                status=agent.status,
                created_at=agent.created_at
            )
            for agent in agents
        ]

    finally:
        # Close the database session.
        db.close()


# Retrieve one agent using its unique UUID.
def get_agent_by_id(agent_id):

    # Open a database session.
    db = SessionLocal()

    try:
        # Search for the agent using its primary key.
        agent = db.query(AgentDB).filter(
            AgentDB.id == agent_id
        ).first()

        # Return None if the agent does not exist.
        if agent is None:
            return None

        # Convert the database record into an API response object.
        return AgentResponse(
            id=agent.id,
            name=agent.name,
            description=agent.description,
            agent_type=agent.agent_type,
            status=agent.status,
            created_at=agent.created_at
        )

    finally:
        # Close the database session.
        db.close()
