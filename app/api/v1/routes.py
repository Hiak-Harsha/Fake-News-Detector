"""
VERIDIAN REST & Real-Time SSE API Endpoints.
Provides asynchronous investigation dispatch, document upload, live SSE milestone streaming, and report retrieval.
"""

import asyncio
import json
from typing import Optional, List
from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.models.entities import FullInvestigationReport
from app.services.pipeline import InvestigationPipeline
from app.services.investigation_repo import investigation_repo
from app.services.url_extractor import URLExtractor

router = APIRouter(prefix="/api/v1", tags=["VERIDIAN Intelligence Engine"])

pipeline = InvestigationPipeline()
url_extractor = URLExtractor()

class InvestigationCreateRequest(BaseModel):
    input_text: str = Field(..., min_length=5, description="Article, factual claim, or URL to investigate")
    input_type: str = Field("AUTO", description="AUTO | ARTICLE | CLAIM | URL")
    depth_mode: str = Field("DEEP", description="QUICK | DEEP | FORENSIC")
    title: Optional[str] = Field(None, description="Optional title")

class InvestigationCreateResponse(BaseModel):
    investigation_id: str
    status: str
    message: str

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    pipeline_ready: bool

@router.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="healthy",
        service="VERIDIAN Information Verification & Intelligence Engine",
        version="2.2.0",
        pipeline_ready=True
    )

@router.post("/investigations", response_model=InvestigationCreateResponse)
async def create_investigation(
    req: InvestigationCreateRequest,
    background_tasks: BackgroundTasks
):
    """
    Asynchronously creates a new investigation job and returns the ID immediately (<50ms).
    Pipeline runs as a background task and streams progress via SSE.
    """
    inv_id = pipeline.generate_investigation_id(req.input_text)
    
    # Create DB record in QUEUED state
    investigation_repo.create_pending_investigation(
        investigation_id=inv_id,
        input_text=req.input_text,
        input_type=req.input_type,
        depth_mode=req.depth_mode,
        title=req.title
    )

    # Launch pipeline as background task
    async def run_pipeline_worker():
        try:
            await pipeline.run_investigation_async(
                input_text=req.input_text,
                input_type=req.input_type,
                depth_mode=req.depth_mode,
                title=req.title,
                investigation_id=inv_id
            )
        except Exception as e:
            investigation_repo.update_status(inv_id, "FAILED", error_message=str(e))
            await investigation_repo.publish_event(inv_id, "INVESTIGATION_FAILED", {"error": str(e)})

    # Schedule background execution
    asyncio.create_task(run_pipeline_worker())

    return InvestigationCreateResponse(
        investigation_id=inv_id,
        status="QUEUED",
        message="Investigation dispatched. Subscribe to /api/v1/investigations/{id}/events for live milestones."
    )

@router.post("/investigations/upload")
async def upload_document_for_investigation(
    file: UploadFile = File(...),
    depth_mode: str = Form("DEEP")
):
    """
    Accepts a document file (.txt, .pdf, .md), extracts the text, and creates an investigation.
    """
    content = await file.read()
    extracted = url_extractor.extract_document_file(content, file.filename or "uploaded_doc")

    if extracted.get("error"):
        raise HTTPException(status_code=400, detail=extracted["error"])

    text = extracted.get("text", "")
    if not text or len(text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Uploaded document contains insufficient extractable text.")

    inv_id = pipeline.generate_investigation_id(text)
    investigation_repo.create_pending_investigation(
        investigation_id=inv_id,
        input_text=text,
        input_type="ARTICLE",
        depth_mode=depth_mode,
        title=f"Document: {file.filename}"
    )

    async def run_worker():
        try:
            await pipeline.run_investigation_async(
                input_text=text,
                input_type="ARTICLE",
                depth_mode=depth_mode,
                title=f"Document: {file.filename}",
                investigation_id=inv_id
            )
        except Exception as e:
            investigation_repo.update_status(inv_id, "FAILED", error_message=str(e))

    asyncio.create_task(run_worker())

    return {
        "investigation_id": inv_id,
        "filename": file.filename,
        "extracted_chars": len(text),
        "status": "QUEUED"
    }

@router.get("/investigations/{investigation_id}/events")
async def stream_investigation_events(investigation_id: str):
    """
    Server-Sent Events (SSE) stream broadcasting real-time pipeline milestone telemetry.
    """
    queue = investigation_repo.subscribe_events(investigation_id)

    async def event_generator():
        try:
            # Yield initial connection confirmation
            yield f"data: {json.dumps({'investigation_id': investigation_id, 'event': 'CONNECTED', 'data': {'status': 'LISTENING'}})}\n\n"

            # Check if investigation is already completed
            existing_report = investigation_repo.get_investigation(investigation_id)
            if existing_report:
                yield f"data: {json.dumps({'investigation_id': investigation_id, 'event': 'INVESTIGATION_COMPLETED', 'data': {'status': 'COMPLETED'}})}\n\n"
                return

            while True:
                try:
                    event_data = await asyncio.wait_for(queue.get(), timeout=25.0)
                    yield f"data: {json.dumps(event_data)}\n\n"

                    if event_data.get("event") in ["INVESTIGATION_COMPLETED", "INVESTIGATION_FAILED"]:
                        break
                except asyncio.TimeoutError:
                    # Keep-alive heartbeat comment
                    yield f": heartbeat\n\n"
        finally:
            investigation_repo.unsubscribe_events(investigation_id, queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

@router.get("/investigations/{investigation_id}", response_model=FullInvestigationReport)
def get_investigation_report(investigation_id: str):
    """
    Retrieves the complete investigation report by ID.
    """
    report = investigation_repo.get_investigation(investigation_id)
    if not report:
        status = investigation_repo.get_investigation_status(investigation_id)
        if status in ["QUEUED", "PROCESSING"]:
            raise HTTPException(status_code=202, detail=f"Investigation is currently {status}.")
        raise HTTPException(status_code=404, detail="Investigation record not found.")
    return report

@router.get("/investigations/{investigation_id}/status")
def get_investigation_status(investigation_id: str):
    """
    Returns the current execution status (QUEUED, PROCESSING, COMPLETED, FAILED).
    """
    status = investigation_repo.get_investigation_status(investigation_id)
    return {"investigation_id": investigation_id, "status": status}

@router.get("/investigations", response_model=List[FullInvestigationReport])
def list_investigations(limit: int = 30):
    """
    Returns recent completed investigations.
    """
    return investigation_repo.list_investigations(limit=limit)

@router.post("/investigations/{investigation_id}/challenge", response_model=FullInvestigationReport)
async def challenge_investigation(investigation_id: str):
    """
    Executes an adversarial counter-evidence search challenging existing conclusions.
    """
    updated = await pipeline.challenge_investigation_async(investigation_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Investigation not found.")
    return updated

# Legacy compatibility route for tests
@router.post("/verify/claim", response_model=FullInvestigationReport)
def legacy_verify_claim(payload: dict):
    claim = payload.get("claim", "")
    return pipeline.verify_claim(claim)

@router.post("/verify/text", response_model=FullInvestigationReport)
def legacy_verify_text(payload: dict):
    text = payload.get("text", "")
    return pipeline.verify_text(text)
