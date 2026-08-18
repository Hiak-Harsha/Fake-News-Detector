"""
VERIDIAN — AI Information Verification & Intelligence Engine.
FastAPI Application Entry Point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.routes import router as api_v1_router

app = FastAPI(
    title="VERIDIAN Intelligence Engine",
    description="Enterprise AI Information Verification & Intelligence Workstation API. Trace claims, discover sources, analyze provenance, and verify evidence.",
    version="2.1.0"
)

# CORS configuration for modern frontend workstations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router)

@app.get("/")
def root():
    return {
        "service": "VERIDIAN Information Verification & Intelligence Engine",
        "tagline": "Trace the claim. Find the evidence.",
        "status": "online",
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
