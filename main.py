"""
VERIDIAN AI Information Verification & Intelligence Workstation.
FastAPI Application Entry Point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.routes import router as api_v1_router
from app.db.database import init_db

# Initialize database tables
init_db()

app = FastAPI(
    title="VERIDIAN Information Verification & Intelligence Engine",
    description="Enterprise research workstation for claim decomposition, multi-provider evidence retrieval, NLI reasoning, source provenance, and grounded synthesis.",
    version="2.2.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Production CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(api_v1_router)

@app.get("/")
def root():
    return {
        "service": "VERIDIAN Information Verification & Intelligence Engine",
        "version": "2.2.0",
        "tagline": "Trace the claim. Find the evidence.",
        "docs": "/docs",
        "api_v1": "/api/v1"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
