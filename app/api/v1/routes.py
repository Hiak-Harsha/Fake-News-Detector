"""
VERIDIAN REST & Real-Time SSE Investigation API Routes.
Provides asynchronous investigation initiation, live event streaming, investigation retrieval,
counter-evidence challenges, and backward-compatible endpoints.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import json
import asyncio

from app.services.pipeline import InvestigationPipeline
from app.services.investigation_repo import InvestigationRepository
from app.models.entities import FullInvestigationReport, EvidenceItem, SourceEntity, EvidenceRelationship

router = APIRouter(prefix="/api/v1", tags=["investigations"])
pipeline = InvestigationPipeline()
repo = InvestigationRepository()

# -----------------------------------------------------------------------------
# Request & Response Schemas
# -----------------------------------------------------------------------------

class CreateInvestigationRequest(BaseModel):
    input_text: str = Field(..., min_length=5, description="Article, single claim, or URL to investigate.")
    input_type: str = Field(default="AUTO", description="AUTO, ARTICLE, CLAIM, or URL.")
    depth_mode: str = Field(default="DEEP", description="QUICK, DEEP, or FORENSIC.")
    title: Optional[str] = None

class CreateInvestigationResponse(BaseModel):
    investigation_id: str
    status: str = "PROCESSING"
    events_url: str

class TextVerificationRequest(BaseModel):
    text: str = Field(..., min_length=10)
    extract_deep_evidence: bool = True

class ClaimVerificationRequest(BaseModel):
    claim: str = Field(..., min_length=5)

class URLVerificationRequest(BaseModel):
    url: str = Field(...)

# -----------------------------------------------------------------------------
# Core Investigation Endpoints
# -----------------------------------------------------------------------------

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "VERIDIAN Information Verification & Intelligence Engine",
        "version": "2.1.0",
        "pipeline_ready": True
    }

@router.post("/investigations", response_model=FullInvestigationReport)
async def create_investigation(req: CreateInvestigationRequest):
    """
    Creates and processes an investigation, returning the comprehensive report.
    """
    # Auto-infer mode if set to AUTO
    inferred_type = req.input_type
    if inferred_type == "AUTO":
        text_clean = req.input_text.strip()
        if text_clean.startswith("http://") or text_clean.startswith("https://"):
            inferred_type = "URL"
        elif len(text_clean.split()) <= 20 and "\n" not in text_clean:
            inferred_type = "CLAIM"
        else:
            inferred_type = "ARTICLE"

    try:
        report = await pipeline.run_investigation_async(
            raw_text=req.input_text,
            input_type=inferred_type,
            title=req.title,
            depth_mode=req.depth_mode
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Investigation failed: {str(e)}")

@router.get("/investigations/{investigation_id}")
def get_investigation(investigation_id: str):
    """Retrieves an investigation by its ID."""
    report = repo.get(investigation_id)
    if not report:
        raise HTTPException(status_code=404, detail="Investigation not found.")
    return report

@router.get("/investigations")
def list_investigations(limit: int = 20):
    """Lists recent session investigations."""
    return repo.list_all(limit=limit)

@router.get("/investigations/{investigation_id}/events")
async def stream_investigation_events(investigation_id: str):
    """
    Server-Sent Events (SSE) stream for live milestone progress.
    """
    queue = repo.subscribe(investigation_id)

    async def event_generator():
        try:
            while True:
                event = await queue.get()
                yield f"data: {json.dumps(event)}\n\n"
                if event.get("event") == "INVESTIGATION_COMPLETED":
                    break
        except asyncio.CancelledError:
            pass
        finally:
            repo.unsubscribe(investigation_id, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.post("/investigations/{investigation_id}/challenge")
async def challenge_investigation(investigation_id: str):
    """
    Executes adversarial counter-evidence search to challenge the current conclusions.
    """
    report = repo.get(investigation_id)
    if not report:
        raise HTTPException(status_code=404, detail="Investigation not found.")

    # Find counter-evidence across claims
    for claim in report.claims:
        counter_query = f"fact check controversy false correction {claim.claim_text}"
        evidence = pipeline.evidence_retriever.retrieve_evidence(counter_query, max_results=2)
        if evidence:
            for ev in evidence:
                ev.relationship = EvidenceRelationship.CONTRADICTS
            claim.evidence.extend(evidence)
            claim.explanation += " [Counter-evidence review conducted]."

    # Re-synthesize
    report.grounded_synthesis = pipeline.synthesizer.synthesize(report.claims)
    repo.save(report)
    return report

# -----------------------------------------------------------------------------
# Backward-Compatible Verification Endpoints
# -----------------------------------------------------------------------------

@router.post("/verify/text", response_model=FullInvestigationReport)
async def verify_text_endpoint(req: TextVerificationRequest):
    return await pipeline.run_investigation_async(req.text, input_type="ARTICLE")

@router.post("/verify/claim", response_model=FullInvestigationReport)
async def verify_claim_endpoint(req: ClaimVerificationRequest):
    return await pipeline.run_investigation_async(req.claim, input_type="CLAIM")

@router.post("/verify/url", response_model=FullInvestigationReport)
async def verify_url_endpoint(req: URLVerificationRequest):
    return await pipeline.run_investigation_async(req.url, input_type="URL")
