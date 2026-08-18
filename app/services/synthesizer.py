"""
VERIDIAN Grounded Intelligence Synthesizer.
Transforms verified claims and cited evidence into transparent, traceable reports
with bracketed inline citations, what-could-change-this critical conditions, and open questions.
"""

from typing import List, Dict, Any
from app.models.entities import AtomicClaim, EvidenceItem, GroundedSummary, CitationItem, VerificationStatus

class GroundedSynthesizer:
    """Produces traceable summaries and citations mapping directly to retrieved evidence."""

    def synthesize(self, claims: List[AtomicClaim]) -> GroundedSummary:
        supported_points = []
        disputed_points = []
        unverified_points = []
        open_questions = []
        citations: List[CitationItem] = []
        citation_counter = 1

        for claim in claims:
            if claim.status in [VerificationStatus.SUPPORTED, VerificationStatus.LIKELY_SUPPORTED]:
                cite_tags = []
                for ev in claim.evidence:
                    pub_str = f", {ev.published_date}" if ev.published_date else ""
                    tag = f"[{ev.source.name}{pub_str}]"
                    if tag not in cite_tags:
                        cite_tags.append(tag)
                    
                    # Add to bibliography
                    citations.append(
                        CitationItem(
                            citation_num=citation_counter,
                            source_name=ev.source.name,
                            domain=ev.source.domain,
                            url=ev.source.url,
                            tier=ev.source.tier.replace("_", " "),
                            snippet=ev.snippet,
                            published_date=ev.published_date
                        )
                    )
                    citation_counter += 1

                tag_str = f" {' '.join(cite_tags)}" if cite_tags else ""
                supported_points.append(f"{claim.claim_text}{tag_str}")

            elif claim.status in [VerificationStatus.CONTRADICTED, VerificationStatus.MIXED, VerificationStatus.MISCONTEXTUALIZED]:
                disputed_points.append(f"{claim.claim_text} — {claim.explanation}")
            else:
                unverified_points.append(f"{claim.claim_text} (lacks external corroboration)")
                open_questions.append(f"No authoritative public record was discovered confirming: '{claim.claim_text}'")

        # Build narrative synthesis
        total_claims = len(claims)
        sup_cnt = len(supported_points)
        disp_cnt = len(disputed_points)
        unv_cnt = len(unverified_points)

        narrative_parts = []
        narrative_parts.append(
            f"Investigation analyzed {total_claims} factual assertion{'s' if total_claims != 1 else ''}. "
            f"Public reporting corroborates {sup_cnt}, disputes {disp_cnt}, and leaves {unv_cnt} unverified."
        )

        if supported_points:
            narrative_parts.append("Key supported assertions:")
            for p in supported_points[:3]:
                narrative_parts.append(f"• {p}")

        if disputed_points:
            narrative_parts.append("Disputed or contradicted elements:")
            for p in disputed_points[:2]:
                narrative_parts.append(f"• {p}")

        # Corrected evidence-grounded version
        if supported_points:
            grounded_version = (
                f"Based on corroborated records, the verified facts establish that: "
                + " ".join([p.split(" [")[0] + "." for p in supported_points])
            )
        else:
            grounded_version = "No claims could be independently corroborated from available external records."

        return GroundedSummary(
            supported_points=supported_points,
            disputed_or_contradicted_points=disputed_points,
            unverified_points=unverified_points,
            evidence_grounded_version=grounded_version,
            narrative_summary="\n\n".join(narrative_parts),
            citations=citations,
            open_questions=open_questions
        )
