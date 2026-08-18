"""
Domain Entities and Data Contracts for TruthLens AI Verification & Intelligence System.
"""

from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class VerificationStatus(str, Enum):
    """Multi-dimensional epistemological status for claims and verification reports."""
    SUPPORTED = "SUPPORTED"                 # Direct, authoritative evidence confirms the claim
    LIKELY_SUPPORTED = "LIKELY_SUPPORTED"   # Strong indirect or majority consensus evidence
    MIXED = "MIXED"                         # Disputed, conflicting reports across credible outlets
    UNSUPPORTED = "UNSUPPORTED"             # No credible corroborating evidence found
    CONTRADICTED = "CONTRADICTED"           # Directly refuted by primary or authoritative sources
    OUTDATED = "OUTDATED"                   # Historically true at one point, but no longer accurate
    UNVERIFIABLE = "UNVERIFIABLE"           # Speculative, private, or epistemically untestable
    DEVELOPING = "DEVELOPING"               # Breaking news event with evolving/provisional facts


class SourceTier(str, Enum):
    PRIMARY = "PRIMARY"                     # Government, official agency, scientific journal, sworn statement
    MAINSTREAM_WIRE = "MAINSTREAM_WIRE"     # Reuters, AP, AFP, BBC, reputable newsrooms
    FACT_CHECKER = "FACT_CHECKER"           # Snopes, PolitiFact, FactCheck.org, FullFact
    REGIONAL_NEWS = "REGIONAL_NEWS"         # Local / regional news outlets
    AGGREGATOR = "AGGREGATOR"               # Content farms, curated syndicators
    UNVERIFIED_BLOG = "UNVERIFIED_BLOG"     # Blogs, social media accounts, unknown domains


class SourceEntity(BaseModel):
    """Represents a discovered publisher or original source."""
    id: str
    name: str
    domain: str
    url: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[str] = None
    tier: SourceTier = SourceTier.REGIONAL_NEWS
    is_primary_source: bool = False
    is_original_origin: bool = False
    reputation_score: float = 0.5


class EvidenceItem(BaseModel):
    """A specific snippet or passage extracted from a source."""
    id: str
    source: SourceEntity
    snippet: str
    relevance_score: float = Field(default=0.0, ge=0.0, le=1.0)
    relationship: str = "NEUTRAL"  # "SUPPORTS" | "CONTRADICTS" | "NEUTRAL"
    published_date: Optional[str] = None
    claim_id: Optional[str] = None


class AtomicClaim(BaseModel):
    """An individual verifiable atomic statement decomposed from text."""
    id: str
    claim_text: str
    subject: str
    predicate: str
    object_or_value: Optional[str] = None
    time_scope: Optional[str] = None
    status: VerificationStatus = VerificationStatus.UNVERIFIABLE
    confidence_score: float = Field(default=0.0, ge=0.0, le=100.0)
    evidence: List[EvidenceItem] = Field(default_factory=list)
    explanation: str = ""


class GroundedSummary(BaseModel):
    """Structured, citation-aware explanation of what is supported vs refuted."""
    supported_points: List[str] = Field(default_factory=list)
    disputed_or_contradicted_points: List[str] = Field(default_factory=list)
    unverified_points: List[str] = Field(default_factory=list)
    timeline_evolution: List[str] = Field(default_factory=list)
    narrative_summary: str = ""
    citations: List[Dict[str, Any]] = Field(default_factory=list)


class SourceTrailNode(BaseModel):
    """A node in the information propagation graph."""
    source_id: str
    source_name: str
    published_time: Optional[str] = None
    tier: SourceTier
    is_root: bool = False
    cites: List[str] = Field(default_factory=list)  # IDs of sources this node references


class FullVerificationReport(BaseModel):
    """Comprehensive verification and intelligence assessment."""
    analysis_id: str
    input_type: str  # "ARTICLE" | "CLAIM" | "URL" | "SCREENSHOT"
    raw_input: str
    title: Optional[str] = None
    overall_status: VerificationStatus
    evidence_strength: float = Field(default=0.0, ge=0.0, le=100.0)
    source_independence_score: float = Field(default=0.0, ge=0.0, le=100.0)
    claims: List[AtomicClaim] = Field(default_factory=list)
    sources: List[SourceEntity] = Field(default_factory=list)
    source_trail: List[SourceTrailNode] = Field(default_factory=list)
    grounded_synthesis: GroundedSummary
    linguistic_signals: List[Dict[str, Any]] = Field(default_factory=list)
    timestamp: str
    epistemic_limitations: str


# API Request Models
class TextVerificationRequest(BaseModel):
    text: str = Field(..., min_length=5, description="Full article text or statement to verify")
    extract_deep_evidence: bool = True

class ClaimVerificationRequest(BaseModel):
    claim: str = Field(..., min_length=5, description="Single atomic claim to verify")

class URLVerificationRequest(BaseModel):
    url: str = Field(..., description="Target webpage URL to ingest and verify")
