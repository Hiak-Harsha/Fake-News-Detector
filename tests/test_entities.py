"""
Unit tests for VERIDIAN domain models and entities graph.
"""

from app.models.entities import (
    SourceEntity,
    SourceTier,
    EvidenceItem,
    AtomicClaim,
    VerificationStatus,
    EvidenceRelationship,
    FullInvestigationReport,
)

def test_source_entity_creation():
    source = SourceEntity(
        id="src_1",
        name="Reuters",
        domain="reuters.com",
        url="https://reuters.com/news/123",
        tier=SourceTier.WIRE_SERVICE,
        is_primary_source=False,
        relationship_confidence=0.9
    )
    assert source.name == "Reuters"
    assert source.tier == SourceTier.WIRE_SERVICE
    assert source.relationship_confidence == 0.9

def test_atomic_claim_and_evidence():
    source = SourceEntity(id="src_who", name="WHO", domain="who.int", tier=SourceTier.GOVERNMENT)
    evidence = EvidenceItem(
        id="ev_1",
        source=source,
        snippet="Clinical trials documented a 14% improvement in outcomes.",
        relevance_score=0.92,
        relationship=EvidenceRelationship.SUPPORTS
    )
    claim = AtomicClaim(
        id="c_1",
        claim_text="Treatment improved outcomes by 14%",
        subject="Treatment",
        predicate="improved",
        status=VerificationStatus.SUPPORTED,
        confidence_score=0.92,
        evidence=[evidence]
    )
    assert claim.subject == "Treatment"
    assert claim.status == VerificationStatus.SUPPORTED
    assert len(claim.evidence) == 1
    assert claim.evidence[0].source.domain == "who.int"
