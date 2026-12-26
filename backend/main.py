# Enable automatic tracing for FastAPI requests.
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Initialize the AgentOps tracing provider.
from backend.services.tracing_service import tracer

from fastapi import FastAPI

from backend.api.agents import router as agent_router
from backend.api.executions import router as execution_router
from backend.api.llm_events import router as llm_events_router
from backend.api.evaluations import router as evaluations_router


app = FastAPI(
    title="AgentOps",
    description="AI Agent Monitoring and Optimization Platform",
    version="1.0.0"
)

# Automatically trace incoming API requests.
FastAPIInstrumentor.instrument_app(app)

# Register agent management endpoints.
app.include_router(agent_router)

# Register execution management endpoints.
app.include_router(execution_router)

# Register LLM monitoring endpoints.
app.include_router(llm_events_router)

# Register evaluation endpoints.
app.include_router(evaluations_router)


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
