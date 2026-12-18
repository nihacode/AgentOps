# Import the function that creates database tables.
from backend.database.database import create_tables

# Create all registered SQLAlchemy tables.
create_tables()

print("AgentOps database tables created successfully!")