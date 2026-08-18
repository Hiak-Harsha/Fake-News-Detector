"""
Integration tests for TruthLens verification pipeline.
"""

import pytest
from app.services.pipeline import TruthLensPipeline
from app.models.entities import VerificationStatus

def test_pipeline_text_verification():
    pipeline = TruthLensPipeline()
    sample_text = (
        "Scientists at the International Energy Agency confirmed solar energy generation "
        "surpassed previous historical milestones in 2025."
    )
    report = pipeline.verify_text(sample_text)

    assert report.analysis_id.startswith("tl_ver_")
    assert report.input_type == "ARTICLE"
    assert len(report.claims) >= 1
    assert report.overall_status in list(VerificationStatus)
    assert 0.0 <= report.evidence_strength <= 100.0
    assert 0.0 <= report.source_independence_score <= 100.0
    assert report.grounded_synthesis is not None
    assert report.epistemic_limitations != ""

def test_pipeline_single_claim_verification():
    pipeline = TruthLensPipeline()
    claim_text = "WHO declared global health guidelines updated for clean water access."
    report = pipeline.verify_claim(claim_text)

    assert report.input_type == "CLAIM"
    assert len(report.claims) == 1
    assert report.claims[0].claim_text == claim_text
