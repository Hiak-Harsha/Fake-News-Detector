"""
Master TruthLens Verification Pipeline Orchestrator.
Integrates claim extraction, evidence retrieval, NLI reasoning, source intelligence, and grounded synthesis.
"""

import uuid
from datetime import datetime
from typing import Optional, Dict, Any, List

from app.models.entities import (
    FullVerificationReport,
    VerificationStatus,
    AtomicClaim,
    SourceEntity,
    EvidenceItem
)
from app.services.claim_extractor import ClaimExtractor
from app.services.evidence_retriever import EvidenceRetriever
from app.services.source_resolver import SourceResolver
from app.services.nli_reasoner import NLIReasoner
from app.services.synthesizer import GroundedSynthesizer
from app.services.url_extractor import URLExtractor
from app.services.analyzer import analyze_linguistic_signals

class TruthLensPipeline:
    """End-to-end AI information verification and intelligence pipeline."""

    def __init__(self):
        self.url_extractor = URLExtractor()
        self.claim_extractor = ClaimExtractor()
        self.evidence_retriever = EvidenceRetriever()
        self.source_resolver = SourceResolver()
        self.nli_reasoner = NLIReasoner()
        self.synthesizer = GroundedSynthesizer()

    def verify_text(
        self,
        text: str,
        input_type: str = "ARTICLE",
        title: Optional[str] = None
    ) -> FullVerificationReport:
        """
        Executes complete verification on input text or article.
        """
        analysis_id = f"tl_ver_{uuid.uuid4().hex[:10]}"
        timestamp = datetime.now().strftime("%b %d, %Y - %H:%M:%S")

        # 1. Surface Linguistic Screening
        signals, stats = analyze_linguistic_signals(text)
        signal_dicts = [
            {"name": s.name, "severity": s.severity, "description": s.description, "detail": s.detail}
            for s in signals
        ]

        # 2. Atomic Claim Extraction
        claims: List[AtomicClaim] = self.claim_extractor.extract_claims(text)

        # 3. Evidence Retrieval & NLI Reasoning for Each Claim
        all_sources: Dict[str, SourceEntity] = {}
        all_evidence_snippets: List[str] = []
        evaluated_claims: List[AtomicClaim] = []

        for claim in claims:
            evidence = self.evidence_retriever.retrieve_evidence_for_claim(claim.claim_text)
            for ev in evidence:
                all_sources[ev.source.id] = ev.source
                all_evidence_snippets.append(ev.snippet)

            evaluated_claim = self.nli_reasoner.evaluate_claim(claim, evidence)
            evaluated_claims.append(evaluated_claim)

        # 4. Source Provenance & Independence Calculation
        sources_list = list(all_sources.values())
        source_independence = self.source_resolver.calculate_source_independence(all_evidence_snippets)
        source_trail = self.source_resolver.build_source_trail(sources_list)

        # 5. Grounded Synthesis & Citations
        summary, overall_status, evidence_strength = self.synthesizer.synthesize(
            evaluated_claims, sources_list
        )

        limitations = (
            "Verification is based on indexed public reporting, fact-checking registries, and wire services. "
            "Developing stories or private communications may have unindexed or rapidly changing facts."
        )

        return FullVerificationReport(
            analysis_id=analysis_id,
            input_type=input_type,
            raw_input=text,
            title=title or (claims[0].claim_text if claims else "Information Verification Report"),
            overall_status=overall_status,
            evidence_strength=evidence_strength,
            source_independence_score=source_independence,
            claims=evaluated_claims,
            sources=sources_list,
            source_trail=source_trail,
            grounded_synthesis=summary,
            linguistic_signals=signal_dicts,
            timestamp=timestamp,
            epistemic_limitations=limitations
        )

    def verify_url(self, url: str) -> FullVerificationReport:
        """
        Ingests web article from URL and verifies its claims.
        """
        extracted = self.url_extractor.fetch_and_extract(url)
        if not extracted["success"] or not extracted["text"]:
            raise ValueError(f"Could not extract readable article content from URL: {url}")

        return self.verify_text(
            text=extracted["text"],
            input_type="URL",
            title=extracted["title"]
        )

    def verify_claim(self, claim_text: str) -> FullVerificationReport:
        """
        Verifies a single target claim proposition.
        """
        return self.verify_text(
            text=claim_text,
            input_type="CLAIM",
            title=f"Claim: {claim_text[:60]}"
        )
