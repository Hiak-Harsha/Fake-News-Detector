"""
VERIDIAN Domain Models & Entities for Information Verification & Intelligence.
Defines rich schemas for atomic claims, publisher credibility tiers, evidence items,
counter-evidence bundles, provenance graphs, and investigation reports.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime
import uuid

class VerificationStatus(str, Enum):
    """Multi-dimensional epistemological status of an atomic claim or investigation."""
    SUPPORTED = "SUPPORTED"
    LIKELY_SUPPORTED = "LIKELY_SUPPORTED"
    MIXED = "MIXED"
    UNSUPPORTED = "UNSUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    OUTDATED = "OUTDATED"
    UNVERIFIABLE = "UNVERIFIABLE"
    DEVELOPING = "DEVELOPING"
    MISCONTEXTUALIZED = "MISCONTEXTUALIZED"
    OPINION = "OPINION"
    UNRESOLVED = "UNRESOLVED"

class SourceTier(str, Enum):
    """Categorization of publisher and institutional credibility tiers."""
    PRIMARY_DOCUMENT = "PRIMARY_DOCUMENT"
    GOVERNMENT = "GOVERNMENT"
    SCIENTIFIC_PAPER = "SCIENTIFIC_PAPER"
    INTERNATIONAL_ORGANIZATION = "INTERNATIONAL_ORGANIZATION"
    WIRE_SERVICE = "WIRE_SERVICE"
    ESTABLISHED_NEWS = "ESTABLISHED_NEWS"
    LOCAL_NEWS = "LOCAL_NEWS"
    FACT_CHECKER = "FACT_CHECKER"
    SPECIALIST_PUBLICATION = "SPECIALIST_PUBLICATION"
    AGGREGATOR = "AGGREGATOR"
    SOCIAL_MEDIA = "SOCIAL_MEDIA"
    PERSONAL_BLOG = "PERSONAL_BLOG"
    UNKNOWN = "UNKNOWN"

    # Backward compatibility aliases
    PRIMARY = "PRIMARY_DOCUMENT"
    MAINSTREAM_WIRE = "WIRE_SERVICE"
    REGIONAL_NEWS = "LOCAL_NEWS"
    UNVERIFIED_BLOG = "PERSONAL_BLOG"


class EvidenceRelationship(str, Enum):
    """Semantic relationship between an evidence snippet and a target claim."""
    SUPPORTS = "SUPPORTS"
    CONTRADICTS = "CONTRADICTS"
    NEUTRAL = "NEUTRAL"
    PARTIALLY_SUPPORTS = "PARTIALLY_SUPPORTS"
    CONTEXTUALIZES = "CONTEXTUALIZES"
    OUTDATES = "OUTDATES"
    QUALIFIES = "QUALIFIES"

class SourceEntity(BaseModel):
    """Represents a discovered publisher, wire service, or institutional source."""
    id: str = Field(default_factory=lambda: f"src_{uuid.uuid4().hex[:8]}")
    name: str
    domain: str
    url: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[str] = None
    retrieved_at: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%d %H:%M:%SZ"))
    tier: SourceTier = SourceTier.UNKNOWN
    is_primary_source: bool = False
    is_earliest_discovered_origin: bool = False
    independence_group: Optional[str] = None
    relationship_confidence: float = Field(default=0.85, ge=0.0, le=1.0)

class EvidenceItem(BaseModel):
    """Specific textual passage retrieved from an external source."""
    id: str = Field(default_factory=lambda: f"ev_{uuid.uuid4().hex[:8]}")
    source: SourceEntity
    snippet: str
    relevance_score: float = Field(default=0.75, ge=0.0, le=1.0)
    relationship: EvidenceRelationship = EvidenceRelationship.NEUTRAL
    published_date: Optional[str] = None
    retrieved_at: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%d %H:%M:%SZ"))
    query_used: Optional[str] = None
    claim_id: Optional[str] = None

class CounterEvidenceBundle(BaseModel):
    """Adversarial counter-evidence retrieved to challenge an initial assessment."""
    counter_snippets: List[EvidenceItem] = Field(default_factory=list)
    contradictions_found: int = 0
    alternative_interpretations: List[str] = Field(default_factory=list)
    impact_on_assessment: str = "No conflicting records discovered."

class AtomicClaim(BaseModel):
    """Discrete, testable proposition extracted from input text."""
    id: str = Field(default_factory=lambda: f"clm_{uuid.uuid4().hex[:8]}")
    claim_text: str
    subject: str
    predicate: str
    object_or_value: Optional[str] = None
    time_scope: Optional[str] = None
    status: VerificationStatus = VerificationStatus.UNRESOLVED
    confidence_score: float = Field(default=0.5, ge=0.0, le=1.0)
    evidence: List[EvidenceItem] = Field(default_factory=list)
    counter_evidence: Optional[CounterEvidenceBundle] = None
    what_could_change_this: List[str] = Field(default_factory=list)
    explanation: str = ""

class CitationItem(BaseModel):
    """Structured citation reference linked to an evidence snippet."""
    citation_num: int
    source_name: str
    domain: str
    url: Optional[str] = None
    tier: str
    snippet: str
    published_date: Optional[str] = None

class TimelineEvent(BaseModel):
    """Chronological event in the emergence and reporting of the claim."""
    id: str = Field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:6]}")
    timestamp: str
    headline: str
    source_name: str
    tier: SourceTier
    description: str

class GroundedSummary(BaseModel):
    """Evidence-grounded intelligence synthesis with inline citations."""
    supported_points: List[str] = Field(default_factory=list)
    disputed_or_contradicted_points: List[str] = Field(default_factory=list)
    unverified_points: List[str] = Field(default_factory=list)
    evidence_grounded_version: str = ""
    narrative_summary: str = ""
    citations: List[CitationItem] = Field(default_factory=list)
    open_questions: List[str] = Field(default_factory=list)

class SourceTrailNode(BaseModel):
    """Node in the information propagation hierarchy."""
    source_id: str
    source_name: str
    published_time: Optional[str] = None
    tier: SourceTier
    is_earliest_origin: bool = False
    cites: List[str] = Field(default_factory=list)
    relationship_to_parent: str = "Reports from"

class LinguisticSignal(BaseModel):
    name: str
    severity: str
    description: str
    detail: str

class FullInvestigationReport(BaseModel):
    """Comprehensive investigation report returned by VERIDIAN."""
    investigation_id: str = Field(default_factory=lambda: f"inv_{uuid.uuid4().hex[:10]}")
    input_type: str = "ARTICLE"
    raw_input: str
    title: Optional[str] = None
    overall_status: VerificationStatus
    evidence_assessment: str = "Strong Corroboration"
    evidence_strength: float = 75.0
    source_independence_score: float = 80.0
    claims_count: int = 0
    supported_claims_count: int = 0
    contradicted_claims_count: int = 0
    unresolved_claims_count: int = 0
    claims: List[AtomicClaim] = Field(default_factory=list)
    sources: List[SourceEntity] = Field(default_factory=list)
    source_trail: List[SourceTrailNode] = Field(default_factory=list)
    timeline: List[TimelineEvent] = Field(default_factory=list)
    grounded_synthesis: GroundedSummary
    linguistic_signals: List[LinguisticSignal] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%d %H:%M:%SZ"))
    models_used: Dict[str, str] = Field(default_factory=lambda: {
        "claim_extractor": "rule-based-svo-extractor-v2",
        "nli_reasoner": "lexical-stance-classifier-v2",
        "retriever": "duckduckgo-multi-query-v2"
    })
    epistemic_limitations: str = (
        "VERIDIAN synthesizes findings strictly based on publicly discoverable news wire records and fact-checking registries. "
        "An assessment of 'Supported' reflects external reporting alignment, not absolute metaphysical truth. "
        "Always cross-reference with primary institutional records."
    )

# Backward compatibility alias
FullVerificationReport = FullInvestigationReport

