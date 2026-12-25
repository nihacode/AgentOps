import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.engine import URL

# Enable OpenTelemetry instrumentation for SQLAlchemy.
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

# Load environment variables from the project root .env file.
load_dotenv()

# Read database credentials securely from environment variables.
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

# Create the SQLAlchemy database engine.
engine = create_engine(DATABASE_URL)

# Automatically trace SQLAlchemy database operations.
SQLAlchemyInstrumentor().instrument(engine=engine)

# Create sessions for database operations.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all database models.
Base = declarative_base()


# Provide and safely close database sessions.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create all database tables defined using SQLAlchemy models.
def create_tables():
    from backend.models import db_models
    Base.metadata.create_all(bind=engine)