from fastapi import FastAPI
from app.api.health_routes import router as health_router

app = FastAPI(
    title="Financial Filings RAG Copilot",
    version="1.0.0"
)

app.include_router(health_router)