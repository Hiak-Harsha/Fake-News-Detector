"""
TruthLens AI Information Verification & Intelligence Engine - Application Server.
"""

import os
import sys

# Ensure root workspace is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes import router as api_v1_router

app = FastAPI(
    title="TruthLens AI Verification & Intelligence API",
    description=(
        "Production AI system for atomic claim extraction, source provenance tracing, "
        "multi-provider evidence retrieval, semantic NLI reasoning, and grounded synthesis."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for Next.js / React and external frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(api_v1_router)

@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to TruthLens AI Information Verification & Intelligence Engine API.",
        "documentation": "/docs",
        "health_check": "/api/v1/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
