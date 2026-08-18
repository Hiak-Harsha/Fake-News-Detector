"""
VERIDIAN core service modules.
"""

from app.services.pipeline import InvestigationPipeline
from app.services.claim_extractor import ClaimExtractor
from app.services.evidence_retriever import EvidenceRetriever
from app.services.source_resolver import SourceResolver
from app.services.nli_reasoner import NLIReasoner
from app.services.synthesizer import GroundedSynthesizer
from app.services.investigation_repo import investigation_repo, InvestigationRepository
from app.services.url_extractor import URLExtractor

__all__ = [
    "InvestigationPipeline",
    "ClaimExtractor",
    "EvidenceRetriever",
    "SourceResolver",
    "NLIReasoner",
    "GroundedSynthesizer",
    "investigation_repo",
    "InvestigationRepository",
    "URLExtractor"
]
