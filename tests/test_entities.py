"""
Unit tests for domain entities and serialization.
"""

import pytest
from app.models.entities import (
    VerificationStatus,
    SourceTier,
    SourceEntity,
    EvidenceItem,
    AtomicClaim,
    GroundedSummary,
    FullVerificationReport
)

def test_source_entity_creation():
    source = SourceEntity(
        id="src_1",
        name="Reuters",
        domain="reuters.com",
        url="https://reuters.com/news/123",
        tier=SourceTier.MAINSTREAM_WIRE,
        is_primary_source=False
    )
    assert source.name == "Reuters"
    assert source.tier == SourceTier.MAINSTREAM_WIRE
    assert source.reputation_score == 0.5

def test_atomic_claim_and_evidence():
    source = SourceEntity(id="src_who", name="WHO", domain="who.int", tier=SourceTier.PRIMARY)
    evidence = EvidenceItem(
        id="ev_1",
        source=source,
        snippet="Clinical trials documented a 14% improvement in outcomes.",
        relevance_score=0.92,
        relationship="SUPPORTS"
    )
    claim = AtomicClaim(
        id="c_1",
        claim_text="Treatment improved outcomes by 14%",
        subject="Treatment",
        predicate="improved",
        status=VerificationStatus.SUPPORTED,
        confidence_score=92.0,
        evidence=[evidence]
    )
    assert claim.status == VerificationStatus.SUPPORTED
    assert len(claim.evidence) == 1
    assert claim.evidence[0].relationship == "SUPPORTS"
