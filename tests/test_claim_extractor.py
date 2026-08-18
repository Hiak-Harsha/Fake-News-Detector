"""
Unit tests for atomic claim extraction service.
"""

import pytest
from app.services.claim_extractor import ClaimExtractor

def test_extract_atomic_claims():
    extractor = ClaimExtractor(min_claim_words=4)
    article = (
        "NASA announced yesterday that astronomers discovered a new exoplanet. "
        "The planet orbits within the habitable zone of its parent star. "
        "Scientists confirmed the atmospheric composition using spectroscopy."
    )
    claims = extractor.extract_claims(article)
    assert len(claims) >= 2
    assert any("NASA" in c.claim_text for c in claims)
    assert any("planet" in c.claim_text for c in claims)

def test_ignore_rhetorical_callouts():
    extractor = ClaimExtractor(min_claim_words=4)
    text = (
        "Click here to subscribe to our newsletter! "
        "The government announced new fiscal tax cuts yesterday in parliament. "
        "Share this with all your friends before it gets deleted!"
    )
    claims = extractor.extract_claims(text)
    assert len(claims) == 1
    assert "government" in claims[0].claim_text.lower()
