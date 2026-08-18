"""
Unit tests for VERIDIAN Semantic Claim Decomposition Engine.
"""

from app.services.claim_extractor import ClaimExtractor
from app.models.entities import VerificationStatus

def test_extract_atomic_claims():
    extractor = ClaimExtractor()
    sample_text = (
        "NASA announced that researchers discovered water on Mars in a 2026 study. "
        "The preliminary data suggests subsurface ice reserves."
    )
    claims = extractor.extract_atomic_claims(sample_text)

    assert len(claims) == 2
    assert "water" in claims[0].claim_text.lower() or "mars" in claims[0].claim_text.lower()
    assert claims[0].subject != ""
    assert claims[0].predicate != ""
    assert claims[0].time_scope in ["in 2026", "Recent"]

def test_attribution_extraction():
    extractor = ClaimExtractor()
    text = "According to the World Health Organization, global vaccination rates increased by 14% this year."
    claims = extractor.extract_atomic_claims(text)

    assert len(claims) == 1
    assert "World Health Organization" in claims[0].subject or "vaccination" in claims[0].claim_text

def test_ignore_rhetorical_clickbait():
    extractor = ClaimExtractor()
    text = (
        "Scientists confirmed the new battery chemistry achieves 500 Wh/kg. "
        "Click here now! "
        "Doctors hate this one simple trick! "
        "Share this before it gets banned!!!"
    )
    claims = extractor.extract_atomic_claims(text)

    assert len(claims) == 1
    assert "battery" in claims[0].claim_text.lower()
