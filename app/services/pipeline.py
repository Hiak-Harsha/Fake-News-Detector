"""
VERIDIAN Master Investigation & Intelligence Pipeline.
Orchestrates claim decomposition, multi-provider evidence retrieval, semantic stance NLI,
source independence & provenance mapping, and grounded synthesis with real-time SSE telemetry.
"""

from typing import Dict, Any, List, Optional
import uuid
import asyncio
from datetime import datetime

from app.models.entities import (
    FullInvestigationReport,
    AtomicClaim,
    SourceEntity,
    EvidenceItem,
    VerificationStatus,
    SourceTier,
    TimelineEvent,
    CounterEvidenceBundle,
    LinguisticSignal,
)
from app.services.claim_extractor import ClaimExtractor
from app.services.url_extractor import URLExtractor
from app.services.evidence_retriever import EvidenceRetriever
from app.services.source_resolver import SourceResolver
from app.services.nli_reasoner import NLIReasoner
from app.services.synthesizer import GroundedSynthesizer
from app.services.analyzer import LinguisticAnalyzer
from app.services.investigation_repo import InvestigationRepository

class InvestigationPipeline:
    """Master orchestrator for the VERIDIAN investigation engine."""

    def __init__(self):
        self.claim_extractor = ClaimExtractor()
        self.url_extractor = URLExtractor()
        self.evidence_retriever = EvidenceRetriever()
        self.source_resolver = SourceResolver()
        self.nli_reasoner = NLIReasoner()
        self.synthesizer = GroundedSynthesizer()
        self.analyzer = LinguisticAnalyzer()
        self.repo = InvestigationRepository()

    async def run_investigation_async(
        self,
        raw_text: str,
        input_type: str = "ARTICLE",
        title: Optional[str] = None,
        depth_mode: str = "DEEP",
        investigation_id: Optional[str] = None
    ) -> FullInvestigationReport:
        """Executes full investigation pipeline while publishing real-time milestone events."""
        inv_id = investigation_id or f"inv_{uuid.uuid4().hex[:10]}"

        # 1. Ingestion
        await self.repo.publish_event(inv_id, "INGESTION_STARTED", {"input_type": input_type})
        extracted_text = raw_text
        source_url = None

        if input_type == "URL":
            url_res = self.url_extractor.fetch_and_extract(raw_text)
            extracted_text = url_res.get("text", "")
            title = url_res.get("title", title)
            source_url = raw_text

        await self.repo.publish_event(inv_id, "INGESTION_COMPLETED", {"title": title})

        # 2. Surface & Framing Signals
        raw_signals = self.analyzer.analyze(extracted_text)
        linguistic_signals = [
            LinguisticSignal(
                name=s.name,
                severity=s.severity,
                description=s.description,
                detail=s.detail
            ) for s in raw_signals
        ]

        # 3. Claim Extraction
        await self.repo.publish_event(inv_id, "CLAIM_EXTRACTION_STARTED")
        claims = self.claim_extractor.extract_claims(extracted_text)
        if not claims:
            # Fallback single claim
            claims = [
                AtomicClaim(
                    id=f"clm_{uuid.uuid4().hex[:6]}",
                    claim_text=extracted_text[:200].strip(),
                    subject="Submitted Topic",
                    predicate="asserts statement",
                    time_scope="Recent",
                    status=VerificationStatus.UNRESOLVED,
                    confidence_score=0.5,
                    explanation="Direct assertion analyzed."
                )
            ]
        await self.repo.publish_event(inv_id, "CLAIM_EXTRACTION_COMPLETED", {"claims_count": len(claims)})

        # 4. Source Discovery & Multi-Provider Evidence Retrieval
        await self.repo.publish_event(inv_id, "EVIDENCE_RETRIEVAL_STARTED")
        all_evidence: List[EvidenceItem] = []
        unique_sources_map: Dict[str, SourceEntity] = {}

        for claim in claims:
            evidence = self.evidence_retriever.retrieve_evidence(claim.claim_text, max_results=4)
            claim.evidence = evidence
            for ev in evidence:
                all_evidence.append(ev)
                unique_sources_map[ev.source.domain] = ev.source

        discovered_sources = list(unique_sources_map.values())
        await self.repo.publish_event(inv_id, "EVIDENCE_RETRIEVAL_COMPLETED", {
            "evidence_count": len(all_evidence),
            "sources_count": len(discovered_sources)
        })

        # 5. Semantic NLI & Stance Reasoner
        await self.repo.publish_event(inv_id, "NLI_STARTED")
        for claim in claims:
            if not claim.evidence:
                claim.status = VerificationStatus.UNVERIFIABLE
                claim.explanation = "No external public reporting or registry evidence was discovered."
                claim.what_could_change_this = [
                    "Publication of official press statements or regulatory filings.",
                    "Peer-reviewed academic research confirming the finding.",
                    "Independent reporting by established wire services."
                ]
            else:
                evaluated_claim = self.nli_reasoner.evaluate_claim(claim, claim.evidence)
                claim.status = evaluated_claim.status
                claim.confidence_score = evaluated_claim.confidence_score
                claim.explanation = evaluated_claim.explanation
                claim.what_could_change_this = [
                    "A primary source refuting or correcting the timeline.",
                    "Evidence establishing that quoted quotes were misattributed.",
                    "Official retraction by the primary reporting publisher."
                ]

        await self.repo.publish_event(inv_id, "NLI_COMPLETED")

        # 6. Source Independence & Provenance Trail
        await self.repo.publish_event(inv_id, "PROVENANCE_STARTED")
        independence_score, independent_clusters = self.source_resolver.calculate_source_independence(all_evidence)
        source_trail = self.source_resolver.build_propagation_trail(discovered_sources)
        await self.repo.publish_event(inv_id, "PROVENANCE_COMPLETED", {
            "independence_score": independence_score,
            "clusters": independent_clusters
        })

        # 7. Grounded Synthesis & Citations
        await self.repo.publish_event(inv_id, "SYNTHESIS_STARTED")
        grounded_synthesis = self.synthesizer.synthesize(claims)

        # 8. Overall Assessment Calculation
        supported_count = sum(1 for c in claims if c.status in [VerificationStatus.SUPPORTED, VerificationStatus.LIKELY_SUPPORTED])
        contradicted_count = sum(1 for c in claims if c.status in [VerificationStatus.CONTRADICTED, VerificationStatus.MISCONTEXTUALIZED])
        unresolved_count = len(claims) - supported_count - contradicted_count

        if supported_count == len(claims) and len(claims) > 0:
            overall_status = VerificationStatus.SUPPORTED
            evidence_assessment = "Strong Corroboration"
        elif contradicted_count > 0 and supported_count > 0:
            overall_status = VerificationStatus.MIXED
            evidence_assessment = "Disputed / Mixed Evidence"
        elif contradicted_count == len(claims) and len(claims) > 0:
            overall_status = VerificationStatus.CONTRADICTED
            evidence_assessment = "Directly Refuted by Records"
        elif supported_count > 0:
            overall_status = VerificationStatus.LIKELY_SUPPORTED
            evidence_assessment = "Majority Supported"
        else:
            overall_status = VerificationStatus.UNVERIFIABLE
            evidence_assessment = "Insufficient Public Evidence"

        evidence_strength = round((supported_count / max(len(claims), 1)) * 100.0, 1)

        # 9. Chronological Timeline
        timeline: List[TimelineEvent] = []
        for i, src in enumerate(discovered_sources[:4]):
            timeline.append(
                TimelineEvent(
                    id=f"evt_{i+1}",
                    timestamp=src.published_at or datetime.utcnow().strftime("%d %b %Y"),
                    headline=f"Reporting published by {src.name}",
                    source_name=src.name,
                    tier=src.tier,
                    description=f"Initial coverage indexed from domain {src.domain}."
                )
            )

        report = FullInvestigationReport(
            investigation_id=inv_id,
            input_type=input_type,
            raw_input=raw_text,
            title=title or (claims[0].claim_text[:80] + "..."),
            overall_status=overall_status,
            evidence_assessment=evidence_assessment,
            evidence_strength=evidence_strength,
            source_independence_score=independence_score,
            claims_count=len(claims),
            supported_claims_count=supported_count,
            contradicted_claims_count=contradicted_count,
            unresolved_claims_count=unresolved_count,
            claims=claims,
            sources=discovered_sources,
            source_trail=source_trail,
            timeline=timeline,
            grounded_synthesis=grounded_synthesis,
            linguistic_signals=linguistic_signals,
            created_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%SZ"),
        )

        # Save to repository
        self.repo.save(report)
        await self.repo.publish_event(inv_id, "INVESTIGATION_COMPLETED", {"report_id": inv_id})
        return report

    def verify_text(self, text: str, extract_deep_evidence: bool = True) -> FullInvestigationReport:
        """Synchronous wrapper for backward compatibility."""
        return asyncio.run(self.run_investigation_async(text, input_type="ARTICLE"))

    def verify_claim(self, claim_text: str) -> FullInvestigationReport:
        """Synchronous wrapper for single claim."""
        return asyncio.run(self.run_investigation_async(claim_text, input_type="CLAIM"))

    def verify_url(self, url: str) -> FullInvestigationReport:
        """Synchronous wrapper for URL extraction."""
        return asyncio.run(self.run_investigation_async(url, input_type="URL"))

# Backward compatibility alias
TruthLensPipeline = InvestigationPipeline
