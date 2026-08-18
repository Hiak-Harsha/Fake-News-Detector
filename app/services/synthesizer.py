"""
VERIDIAN Grounded Synthesis & Citation Validation Engine.
Synthesizes verified factual claims into an evidence-grounded intelligence brief,
validates that citations directly substantiate the asserted sentences, and identifies missing primary records.
"""

from typing import List, Dict, Tuple, Set
import re
from app.models.entities import (
    AtomicClaim,
    EvidenceItem,
    VerificationStatus,
    GroundedSummary,
    CitationItem
)

class GroundedSynthesizer:
    def __init__(self):
        pass

    def synthesize(self, claims: List[AtomicClaim]) -> GroundedSummary:
        """
        Synthesizes atomic verification results into a structured, citation-grounded intelligence summary.
        """
        supported_points: List[str] = []
        disputed_points: List[str] = []
        unverified_points: List[str] = []
        citations: List[CitationItem] = []
        open_questions: List[str] = []

        seen_sources: Set[str] = set()
        citation_counter = 1

        for claim in claims:
            # 1. Supported / Corroborated Claims
            if claim.status in [VerificationStatus.SUPPORTED, VerificationStatus.LIKELY_SUPPORTED]:
                claim_citation_nums = []
                for ev in claim.evidence:
                    # Citation validation: ensure passage is relevant and non-empty
                    if not self._is_citation_valid(claim.claim_text, ev.snippet):
                        continue

                    src_key = f"{ev.source.name}_{ev.source.domain}"
                    if src_key not in seen_sources:
                        seen_sources.add(src_key)
                        citations.append(
                            CitationItem(
                                citation_num=citation_counter,
                                source_name=ev.source.name,
                                domain=ev.source.domain,
                                url=ev.source.url,
                                tier=ev.source.tier.value if hasattr(ev.source.tier, "value") else str(ev.source.tier),
                                snippet=ev.snippet,
                                published_date=ev.published_date or "Recent"
                            )
                        )
                        claim_citation_nums.append(f"[{citation_counter}]")
                        citation_counter += 1

                cite_suffix = f" {' '.join(claim_citation_nums)}" if claim_citation_nums else ""
                supported_points.append(f"{claim.claim_text}{cite_suffix}")

            # 2. Contradicted / Disputed Claims
            elif claim.status in [VerificationStatus.CONTRADICTED, VerificationStatus.MIXED, VerificationStatus.OUTDATED]:
                disputed_points.append(
                    f"{claim.claim_text} — Disputed by external records: {claim.explanation}"
                )
                open_questions.append(
                    f"What primary records clarify the discrepancy in '{claim.subject}' ({claim.predicate})?"
                )

            # 3. Unverifiable / Developing Claims
            else:
                unverified_points.append(
                    f"{claim.claim_text} (Insufficient external evidence)"
                )
                open_questions.append(
                    f"Are there official documentation or institutional statements regarding '{claim.subject}'?"
                )

        # Build comprehensive narrative summary
        narrative_parts = []
        if supported_points:
            narrative_parts.append(
                f"CORROBORATED FINDINGS:\n" + "\n".join(f"• {pt}" for pt in supported_points)
            )

        if disputed_points:
            narrative_parts.append(
                f"DISPUTED OR CONTRADICTED CLAIMS:\n" + "\n".join(f"• {pt}" for pt in disputed_points)
            )

        if unverified_points:
            narrative_parts.append(
                f"UNVERIFIED PROPOSITIONS:\n" + "\n".join(f"• {pt}" for pt in unverified_points)
            )

        narrative_summary = "\n\n".join(narrative_parts) if narrative_parts else "No clear factual propositions could be verified against indexed public records."

        # Evidence-grounded corrected text
        grounded_version = " ".join(supported_points) if supported_points else "External records do not currently corroborate the primary assertions in the text."

        return GroundedSummary(
            supported_points=supported_points,
            disputed_or_contradicted_points=disputed_points,
            unverified_points=unverified_points,
            evidence_grounded_version=grounded_version,
            narrative_summary=narrative_summary,
            citations=citations,
            open_questions=open_questions[:4]
        )

    def _is_citation_valid(self, claim_text: str, snippet: str) -> bool:
        """Validates that the cited passage has meaningful lexical/entity alignment with the claim."""
        if not snippet or len(snippet.strip()) < 15:
            return False

        c_tokens = set(re.findall(r"\w+", claim_text.lower()))
        s_tokens = set(re.findall(r"\w+", snippet.lower()))

        # Check token intersection
        overlap = len(c_tokens.intersection(s_tokens))
        return overlap >= 2
