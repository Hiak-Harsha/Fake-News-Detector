"""
Grounded Synthesis & Citation Engine for TruthLens.
Produces structured, fact-traceable summaries with verified source citations.
"""

from typing import List, Dict, Any, Tuple
from app.models.entities import (
    AtomicClaim,
    EvidenceItem,
    SourceEntity,
    GroundedSummary,
    VerificationStatus
)

class GroundedSynthesizer:
    """Generates evidence-grounded explanations with transparent citations."""

    def synthesize(
        self,
        claims: List[AtomicClaim],
        all_sources: List[SourceEntity]
    ) -> Tuple[GroundedSummary, VerificationStatus, float]:
        """
        Synthesizes claim-by-claim verdicts into a cohesive grounded report.
        Returns: (GroundedSummary, overall_status, overall_evidence_strength)
        """
        supported_points: List[str] = []
        disputed_points: List[str] = []
        unverified_points: List[str] = []
        citations: List[Dict[str, Any]] = []

        citation_index = 1
        source_map = {s.id: s for s in all_sources}

        status_counts = {
            VerificationStatus.SUPPORTED: 0,
            VerificationStatus.LIKELY_SUPPORTED: 0,
            VerificationStatus.MIXED: 0,
            VerificationStatus.CONTRADICTED: 0,
            VerificationStatus.UNSUPPORTED: 0,
            VerificationStatus.UNVERIFIABLE: 0
        }

        total_confidence = 0.0

        for claim in claims:
            status_counts[claim.status] = status_counts.get(claim.status, 0) + 1
            total_confidence += claim.confidence_score

            # Gather cited evidence
            claim_citations = []
            for ev in claim.evidence[:2]:
                src = source_map.get(ev.source.id, ev.source)
                citations.append({
                    "citation_num": citation_index,
                    "source_name": src.name,
                    "domain": src.domain,
                    "url": src.url,
                    "tier": src.tier.value,
                    "snippet": ev.snippet[:180] + "..." if len(ev.snippet) > 180 else ev.snippet
                })
                claim_citations.append(f"[{citation_index}]")
                citation_index += 1

            citation_str = " ".join(claim_citations) if claim_citations else "[Uncited]"

            if claim.status in [VerificationStatus.SUPPORTED, VerificationStatus.LIKELY_SUPPORTED]:
                supported_points.append(f"{claim.claim_text} {citation_str}")
            elif claim.status in [VerificationStatus.CONTRADICTED, VerificationStatus.MIXED]:
                disputed_points.append(f"{claim.claim_text} ({claim.explanation}) {citation_str}")
            else:
                unverified_points.append(f"{claim.claim_text} (Insufficient external evidence)")

        # Overall Status Resolution
        total_claims = max(1, len(claims))
        avg_confidence = round(total_confidence / total_claims, 1)

        if status_counts[VerificationStatus.CONTRADICTED] >= 1 and status_counts[VerificationStatus.SUPPORTED] == 0:
            overall_status = VerificationStatus.CONTRADICTED
        elif status_counts[VerificationStatus.CONTRADICTED] >= 1 or status_counts[VerificationStatus.MIXED] >= 1:
            overall_status = VerificationStatus.MIXED
        elif status_counts[VerificationStatus.SUPPORTED] >= (total_claims // 2 + 1):
            overall_status = VerificationStatus.SUPPORTED
        elif status_counts[VerificationStatus.LIKELY_SUPPORTED] >= 1:
            overall_status = VerificationStatus.LIKELY_SUPPORTED
        else:
            overall_status = VerificationStatus.UNVERIFIABLE

        # Narrative generation
        narrative_parts = []
        if supported_points:
            narrative_parts.append(f"Available reporting corroborates {len(supported_points)} key factual points.")
        if disputed_points:
            narrative_parts.append(f"Crucially, {len(disputed_points)} assertions are disputed or directly contradicted by external records.")
        if unverified_points:
            narrative_parts.append(f"{len(unverified_points)} claims could not be independently corroborated with high confidence.")

        narrative_summary = " ".join(narrative_parts) if narrative_parts else "Analysis inconclusive based on available evidence."

        summary = GroundedSummary(
            supported_points=supported_points,
            disputed_or_contradicted_points=disputed_points,
            unverified_points=unverified_points,
            narrative_summary=narrative_summary,
            citations=citations
        )

        return summary, overall_status, avg_confidence
