# Enable automatic tracing for FastAPI requests.
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Initialize the AgentOps tracing provider.
from backend.services.tracing_service import tracer

from fastapi import FastAPI
from backend.api.agents import router as agent_router
from backend.api.executions import router as execution_router

from backend.api.llm_events import router as llm_events_router

app = FastAPI(
    title="AgentOps",
    description="AI Agent Monitoring and Optimization Platform",
    version="1.0.0"
)

# Automatically trace incoming API requests.
FastAPIInstrumentor.instrument_app(app)

# This registers all three agent endpoints with our main FastAPI application.
app.include_router(agent_router)

app.include_router(execution_router)

# Make LLM monitoring endpoints available through FastAPI.
app.include_router(llm_events_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AgentOps",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
