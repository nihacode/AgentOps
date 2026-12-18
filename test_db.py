
from sqlalchemy import text

# Import the configured database engine.
from backend.database.database import engine

try:
    # Open a connection to PostgreSQL.
    with engine.connect() as connection:

        # Ask PostgreSQL to return its current version.
        result = connection.execute(
            text("SELECT version();")
        )

        print("Database connected successfully!")
        print(result.fetchone()[0])

except Exception as error:
    print("Database connection failed:")
    print(error)
