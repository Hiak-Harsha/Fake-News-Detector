"""
REST API Router v1 for TruthLens Information Verification.
"""

from fastapi import APIRouter, HTTPException, status
from app.models.entities import (
    FullVerificationReport,
    TextVerificationRequest,
    ClaimVerificationRequest,
    URLVerificationRequest
)
from app.services.pipeline import TruthLensPipeline

router = APIRouter(prefix="/api/v1", tags=["Verification & Intelligence"])

# Global pipeline instance
pipeline = TruthLensPipeline()

@router.get("/health", summary="Health and Pipeline Status")
async def health_check():
    """Returns runtime health status and pipeline component availability."""
    return {
        "status": "healthy",
        "service": "TruthLens Information Verification & Intelligence Engine",
        "version": "2.0.0",
        "pipeline_ready": True
    }

@router.post(
    "/verify/text",
    response_model=FullVerificationReport,
    summary="Verify Full Article or Statement"
)
async def verify_text(payload: TextVerificationRequest):
    """
    Ingests an article or text statement, decomposes it into atomic claims,
    retrieves evidence, analyzes source provenance, and produces a grounded intelligence report.
    """
    try:
        report = pipeline.verify_text(payload.text, input_type="ARTICLE")
        return report
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Verification pipeline error: {str(e)}"
        )

@router.post(
    "/verify/claim",
    response_model=FullVerificationReport,
    summary="Verify Single Atomic Claim"
)
async def verify_claim(payload: ClaimVerificationRequest):
    """
    Verifies a single testable factual proposition against external sources.
    """
    try:
        report = pipeline.verify_claim(payload.claim)
        return report
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Claim verification error: {str(e)}"
        )

@router.post(
    "/verify/url",
    response_model=FullVerificationReport,
    summary="Ingest Webpage URL and Verify Content"
)
async def verify_url(payload: URLVerificationRequest):
    """
    Fetches clean article text and metadata from a target webpage URL and verifies its claims.
    """
    try:
        report = pipeline.verify_url(payload.url)
        return report
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(val_err)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"URL verification error: {str(e)}"
        )
