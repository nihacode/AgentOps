
from fastapi import FastAPI
from backend.api.agents import router as agent_router
from backend.api.executions import router as execution_router

app = FastAPI(
    title="AgentOps",
    description="AI Agent Monitoring and Optimization Platform",
    version="1.0.0"
)

# This registers all three agent endpoints with our main FastAPI application.
app.include_router(agent_router)


app.include_router(execution_router)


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
