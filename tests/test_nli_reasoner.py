"""
Unit tests for VERIDIAN Semantic NLI & Stance Reasoner.
"""

from app.services.nli_reasoner import NLIReasoner
from app.models.entities import AtomicClaim, EvidenceItem, SourceEntity, SourceTier, VerificationStatus, EvidenceRelationship

def test_nli_direct_support():
    reasoner = NLIReasoner()
    claim = "Solar photovoltaic efficiency increased by 14% in laboratory trials."
    evidence = "Independent researchers confirmed a 14% efficiency improvement across solar photovoltaic testing."

    rel, conf = reasoner.classify_stance(claim, evidence)
    assert rel == EvidenceRelationship.SUPPORTS
    assert conf >= 0.70

def test_nli_explicit_contradiction():
    reasoner = NLIReasoner()
    claim = "City officials approved the construction of a chemical plant near the river."
    evidence = "City council members denied reports and firmly rejected claims of approving any chemical plant near the river."

    rel, conf = reasoner.classify_stance(claim, evidence)
    assert rel == EvidenceRelationship.CONTRADICTS
    assert conf >= 0.80

def test_nli_numeric_contradiction():
    reasoner = NLIReasoner()
    claim = "The economic ministry reported GDP growth of 7.2% for the third quarter."
    evidence = "Quarterly national accounts released by the statistical bureau revealed GDP grew by only 2.1%."

    rel, conf = reasoner.classify_stance(claim, evidence)
    assert rel == EvidenceRelationship.CONTRADICTS

def test_claim_evaluation_aggregation():
    reasoner = NLIReasoner()
    source = SourceEntity(id="src_1", name="Reuters", domain="reuters.com", tier=SourceTier.WIRE_SERVICE)
    
    ev_support_1 = EvidenceItem(id="e1", source=source, snippet="Researchers confirmed the 14% solar efficiency milestone.", relevance_score=0.9, relationship=EvidenceRelationship.NEUTRAL)
    ev_support_2 = EvidenceItem(id="e2", source=source, snippet="Laboratory findings verified the 14% efficiency increase.", relevance_score=0.88, relationship=EvidenceRelationship.NEUTRAL)

    claim = AtomicClaim(
        id="c1",
        claim_text="Solar efficiency improved by 14%",
        subject="Solar efficiency",
        predicate="improved",
        status=VerificationStatus.UNRESOLVED,
        confidence_score=0.5,
        evidence=[ev_support_1, ev_support_2]
    )

    evaluated = reasoner.evaluate_claim(claim)
    assert evaluated.status == VerificationStatus.SUPPORTED
    assert evaluated.confidence_score >= 0.85
