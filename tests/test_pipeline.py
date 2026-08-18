"""
Integration tests for the end-to-end VERIDIAN InvestigationPipeline.
"""

from app.services.pipeline import InvestigationPipeline
from app.models.entities import VerificationStatus

def test_pipeline_text_verification():
    pipeline = InvestigationPipeline()
    sample_text = (
        "Scientists at the International Energy Agency confirmed solar energy generation "
        "surpassed previous historical milestones in 2025."
    )
    report = pipeline.verify_text(sample_text)

    assert report.investigation_id.startswith("inv_")
    assert report.overall_status in [
        VerificationStatus.SUPPORTED,
        VerificationStatus.LIKELY_SUPPORTED,
        VerificationStatus.MIXED,
        VerificationStatus.UNVERIFIABLE,
        VerificationStatus.DEVELOPING
    ]
    assert len(report.claims) >= 1
    assert report.grounded_synthesis is not None
    assert report.source_independence_score >= 0.0

def test_pipeline_single_claim_verification():
    pipeline = InvestigationPipeline()
    claim_text = "WHO declared global health guidelines updated for clean water access."
    report = pipeline.verify_claim(claim_text)

    assert report.investigation_id.startswith("inv_")
    assert len(report.claims) == 1
    assert report.claims[0].claim_text == claim_text
