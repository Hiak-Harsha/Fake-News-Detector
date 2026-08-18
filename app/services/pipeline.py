"""
VERIDIAN Investigation Pipeline Orchestrator.
Coordinates asynchronous end-to-end fact verification, claim decomposition, multi-provider evidence retrieval,
NLI stance reasoning, source independence provenance, grounded synthesis, and real-time SSE telemetry.
"""

import asyncio
import hashlib
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any

from app.models.entities import (
    FullInvestigationReport,
    VerificationStatus,
    SourceEntity,
    SourceTier,
    TimelineEvent,
    CounterEvidenceBundle,
    EvidenceItem
)
from app.services.claim_extractor import ClaimExtractor
from app.services.evidence_retriever import EvidenceRetriever
from app.services.source_resolver import SourceResolver
from app.services.nli_reasoner import NLIReasoner
from app.services.synthesizer import GroundedSynthesizer
from app.services.analyzer import LinguisticAnalyzer
from app.services.url_extractor import URLExtractor
from app.services.investigation_repo import investigation_repo

class InvestigationPipeline:
    def __init__(self):
        self.claim_extractor = ClaimExtractor()
        self.evidence_retriever = EvidenceRetriever()
        self.source_resolver = SourceResolver()
        self.nli_reasoner = NLIReasoner()
        self.synthesizer = GroundedSynthesizer()
        self.linguistic_analyzer = LinguisticAnalyzer()
        self.url_extractor = URLExtractor()

    def _get_utc_now(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")

    def generate_investigation_id(self, text: str) -> str:
        h = hashlib.sha256(f"{text}_{self._get_utc_now()}".encode("utf-8")).hexdigest()[:10]
        return f"inv_{h}"

    async def run_investigation_async(
        self,
        input_text: str,
        input_type: str = "AUTO",
        depth_mode: str = "DEEP",
        title: Optional[str] = None,
        investigation_id: Optional[str] = None
    ) -> FullInvestigationReport:
        """
        Asynchronously executes the full investigation pipeline with real-time SSE progress telemetry.
        """
        inv_id = investigation_id or self.generate_investigation_id(input_text)
        investigation_repo.update_status(inv_id, "PROCESSING")

        # Step 1: Input Ingestion
        await investigation_repo.publish_event(inv_id, "INGESTION_STARTED", {"input_type": input_type, "depth_mode": depth_mode})
        
        raw_text = input_text.strip()
        inferred_type = input_type

        if input_type == "AUTO":
            if raw_text.startswith("http://") or raw_text.startswith("https://"):
                inferred_type = "URL"
            elif len(raw_text.split()) <= 25 and "\n" not in raw_text:
                inferred_type = "CLAIM"
            else:
                inferred_type = "ARTICLE"

        if inferred_type == "URL":
            extracted = self.url_extractor.extract_article(raw_text)
            text_to_analyze = extracted.get("text", "") or raw_text
            extracted_title = extracted.get("title", "")
            if extracted_title and not title:
                title = extracted_title
        else:
            text_to_analyze = raw_text

        await investigation_repo.publish_event(inv_id, "INGESTION_COMPLETED", {"detected_type": inferred_type, "char_count": len(text_to_analyze)})

        # Step 2: Atomic Claim Decomposition
        await investigation_repo.publish_event(inv_id, "CLAIM_EXTRACTION_STARTED", {})
        
        if inferred_type == "CLAIM":
            claims = self.claim_extractor.extract_atomic_claims(text_to_analyze)
            if not claims:
                claims = [
                    self.claim_extractor._parse_semantic_components(text_to_analyze, 1) or
                    self.claim_extractor.extract_atomic_claims(text_to_analyze)[0]
                ]
        else:
            claims = self.claim_extractor.extract_atomic_claims(text_to_analyze)

        max_claims = 3 if depth_mode == "QUICK" else (6 if depth_mode == "DEEP" else 10)
        claims = claims[:max_claims]

        await investigation_repo.publish_event(inv_id, "CLAIM_EXTRACTION_COMPLETED", {"claims_count": len(claims)})

        # Step 3: Multi-Provider Evidence Retrieval
        await investigation_repo.publish_event(inv_id, "EVIDENCE_RETRIEVAL_STARTED", {})
        
        all_discovered_sources: Dict[str, SourceEntity] = {}
        all_evidence_items: List[EvidenceItem] = []

        max_results_per_claim = 3 if depth_mode == "QUICK" else (5 if depth_mode == "DEEP" else 8)

        for claim in claims:
            evidence_for_claim = self.evidence_retriever.retrieve_evidence_for_claim(
                claim_text=claim.claim_text,
                subject=claim.subject,
                predicate=claim.predicate,
                max_results=max_results_per_claim,
                depth_mode=depth_mode,
                fetch_full_content=(depth_mode in ["DEEP", "FORENSIC"])
            )
            claim.evidence = evidence_for_claim
            all_evidence_items.extend(evidence_for_claim)

            for ev in evidence_for_claim:
                all_discovered_sources[ev.source.id] = ev.source

        await investigation_repo.publish_event(inv_id, "EVIDENCE_RETRIEVAL_COMPLETED", {
            "evidence_items_count": len(all_evidence_items),
            "sources_count": len(all_discovered_sources)
        })

        # Step 4: Semantic NLI & Stance Reasoning
        await investigation_repo.publish_event(inv_id, "NLI_STARTED", {})
        
        evaluated_claims = []
        supported_count = 0
        contradicted_count = 0
        unresolved_count = 0

        for claim in claims:
            evaluated = self.nli_reasoner.evaluate_claim(claim)
            evaluated_claims.append(evaluated)

            if evaluated.status in [VerificationStatus.SUPPORTED, VerificationStatus.LIKELY_SUPPORTED]:
                supported_count += 1
            elif evaluated.status in [VerificationStatus.CONTRADICTED, VerificationStatus.MIXED]:
                contradicted_count += 1
            else:
                unresolved_count += 1

        await investigation_repo.publish_event(inv_id, "NLI_COMPLETED", {
            "supported": supported_count,
            "contradicted": contradicted_count,
            "unresolved": unresolved_count
        })

        # Step 5: Source Independence & Provenance Trail
        await investigation_repo.publish_event(inv_id, "PROVENANCE_STARTED", {})
        
        sources_list = list(all_discovered_sources.values())
        independence_score, cluster_count = self.source_resolver.calculate_source_independence(all_evidence_items)
        provenance_trail = self.source_resolver.build_provenance_trail(sources_list, all_evidence_items)

        # Build chronological timeline
        timeline: List[TimelineEvent] = []
        for idx, node in enumerate(provenance_trail[:5]):
            timeline.append(
                TimelineEvent(
                    id=f"tl_evt_{idx}",
                    timestamp=node.published_time or "Recent",
                    headline=f"Reporting by {node.source_name}",
                    source_name=node.source_name,
                    tier=node.tier,
                    description=node.relationship_to_parent
                )
            )

        await investigation_repo.publish_event(inv_id, "PROVENANCE_COMPLETED", {
            "independence_score": independence_score,
            "trail_nodes": len(provenance_trail)
        })

        # Step 6: Grounded Synthesis & Citations
        await investigation_repo.publish_event(inv_id, "SYNTHESIS_STARTED", {})
        
        grounded_synthesis = self.synthesizer.synthesize(evaluated_claims)
        linguistic_signals = self.linguistic_analyzer.analyze_signals(text_to_analyze)

        # Overall Status
        if contradicted_count >= 1 and supported_count == 0:
            overall_status = VerificationStatus.CONTRADICTED
            assessment = "Contradicted by external institutional records and fact-checking registries."
        elif contradicted_count >= 1 and supported_count >= 1:
            overall_status = VerificationStatus.MIXED
            assessment = "Conflicting assertions. Part of the claim is corroborated while other elements are disputed."
        elif supported_count >= max(1, len(evaluated_claims) // 2):
            overall_status = VerificationStatus.SUPPORTED
            assessment = "Corroborated by independent external reporting and institutional records."
        elif supported_count >= 1:
            overall_status = VerificationStatus.LIKELY_SUPPORTED
            assessment = "Partial corroboration found. Additional independent confirmation recommended."
        else:
            overall_status = VerificationStatus.UNVERIFIABLE
            assessment = "Insufficient authoritative public evidence found to confirm factual accuracy."

        # Compile Complete Report
        report = FullInvestigationReport(
            investigation_id=inv_id,
            input_type=inferred_type,
            raw_input=raw_text,
            title=title or (raw_text[:70] + ("..." if len(raw_text) > 70 else "")),
            overall_status=overall_status,
            evidence_assessment=assessment,
            evidence_strength=round(min(1.0, max(0.2, (supported_count * 0.3) + (independence_score / 200))), 2),
            source_independence_score=independence_score,
            claims_count=len(evaluated_claims),
            supported_claims_count=supported_count,
            contradicted_claims_count=contradicted_count,
            unresolved_claims_count=unresolved_count,
            claims=evaluated_claims,
            sources=sources_list,
            source_trail=provenance_trail,
            timeline=timeline,
            grounded_synthesis=grounded_synthesis,
            linguistic_signals=linguistic_signals,
            created_at=self._get_utc_now(),
            models_used={
                "claim_decomposition": "Veridian-Syntactic-Extractor-v2",
                "nli_reasoner": "Veridian-Semantic-NLI-Engine-v2",
                "retriever": "Multi-Provider-Live-Index-v2",
                "provenance": "Jaccard-Lexical-Clustering-v2"
            },
            epistemic_limitations="Conclusions reflect indexed public records and external reporting alignment, not absolute metaphysical truth. Always cross-reference with primary institutional records."
        )

        # Save to database repository
        investigation_repo.save_investigation(report)

        # Final Event
        await investigation_repo.publish_event(inv_id, "INVESTIGATION_COMPLETED", {
            "investigation_id": inv_id,
            "overall_status": overall_status.value if hasattr(overall_status, "value") else str(overall_status)
        })

        return report

    def verify_text(self, text: str, depth_mode: str = "DEEP") -> FullInvestigationReport:
        """Synchronous wrapper for tests."""
        return asyncio.run(self.run_investigation_async(text, input_type="ARTICLE", depth_mode=depth_mode))

    def verify_claim(self, claim: str, depth_mode: str = "DEEP") -> FullInvestigationReport:
        """Synchronous wrapper for single claim tests."""
        return asyncio.run(self.run_investigation_async(claim, input_type="CLAIM", depth_mode=depth_mode))

    async def challenge_investigation_async(self, investigation_id: str) -> Optional[FullInvestigationReport]:
        """
        Executes adversarial counter-evidence search challenging existing conclusions.
        """
        report = investigation_repo.get_investigation(investigation_id)
        if not report:
            return None

        # Re-run each claim with explicit adversarial query angles
        for claim in report.claims:
            counter_results = self.evidence_retriever.retrieve_evidence_for_claim(
                claim_text=f"{claim.claim_text} false debunked contradiction",
                subject=claim.subject,
                max_results=3,
                depth_mode="FORENSIC"
            )
            if counter_results:
                claim.counter_evidence = CounterEvidenceBundle(
                    counter_snippets=counter_results,
                    contradictions_found=len(counter_results),
                    alternative_interpretations=[
                        f"Investigating potential counter-reporting from {ev.source.name}" for ev in counter_results
                    ],
                    impact_on_assessment="Adversarial search identified potential alternative viewpoints requiring closer inspection."
                )

        investigation_repo.save_investigation(report)
        return report
