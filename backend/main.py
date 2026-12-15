from fastapi import FastAPI

app = FastAPI(
    title="AgentOps",
    description="AI Agent Monitoring and Optimization Platform",
    version="1.0.0"
)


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