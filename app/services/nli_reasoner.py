"""
Natural Language Inference (NLI) and Claim-Evidence Reasoning Engine for TruthLens.
Evaluates semantic stance (SUPPORTS, CONTRADICTS, NEUTRAL) and computes claim verification statuses.
"""

from typing import List, Tuple
import re

from app.models.entities import AtomicClaim, EvidenceItem, VerificationStatus

# Refutation and debunking semantic cues
CONTRADICTION_CUES = [
    "false", "debunked", "unfounded", "hoax", "inaccurate", "misleading",
    "no evidence", "refuted", "denied", "fabricated", "incorrect", "disproven",
    "contrary to claims", "does not show", "misrepresented", "altered"
]

# Corroboration semantic cues
SUPPORT_CUES = [
    "confirmed", "verified", "announced", "published", "proved", "reported by",
    "official statement", "found that", "shows that", "data reveals",
    "peer-reviewed", "documented", "authorized", "approved"
]

class NLIReasoner:
    """Evaluates semantic agreement and computes multi-dimensional claim verdicts."""

    def score_evidence_relationship(self, claim_text: str, snippet: str) -> Tuple[str, float]:
        """
        Determines whether an evidence passage supports, contradicts, or is neutral towards a claim.
        Returns: (relationship, confidence_score)
        """
        claim_lower = claim_text.lower()
        snippet_lower = snippet.lower()

        # Check for direct debunking / contradiction keywords
        contradiction_hits = sum(1 for cue in CONTRADICTION_CUES if cue in snippet_lower)
        support_hits = sum(1 for cue in SUPPORT_CUES if cue in snippet_lower)

        # Keyword intersection
        claim_tokens = set(re.findall(r'\b[a-zA-Z]{4,}\b', claim_lower))
        snippet_tokens = set(re.findall(r'\b[a-zA-Z]{4,}\b', snippet_lower))
        overlap = len(claim_tokens.intersection(snippet_tokens))

        if contradiction_hits >= 1:
            return "CONTRADICTS", min(0.95, 0.65 + (contradiction_hits * 0.15))
        elif support_hits >= 1 and overlap >= 2:
            return "SUPPORTS", min(0.92, 0.60 + (support_hits * 0.12))
        elif overlap >= 3:
            return "SUPPORTS", 0.70
        else:
            return "NEUTRAL", 0.50

    def evaluate_claim(self, claim: AtomicClaim, evidence_list: List[EvidenceItem]) -> AtomicClaim:
        """
        Synthesizes multiple evidence items to assign a definitive VerificationStatus to the claim.
        """
        if not evidence_list:
            claim.status = VerificationStatus.UNVERIFIABLE
            claim.confidence_score = 30.0
            claim.explanation = "No external corroborating or refuting evidence could be retrieved."
            return claim

        support_count = 0
        contradict_count = 0
        neutral_count = 0
        updated_evidence: List[EvidenceItem] = []

        for item in evidence_list:
            rel, score = self.score_evidence_relationship(claim.claim_text, item.snippet)
            item.relationship = rel
            item.relevance_score = score
            updated_evidence.append(item)

            if rel == "SUPPORTS":
                support_count += 1
            elif rel == "CONTRADICTS":
                contradict_count += 1
            else:
                neutral_count += 1

        claim.evidence = updated_evidence

        # Determine aggregate claim status
        if contradict_count >= 1 and support_count == 0:
            claim.status = VerificationStatus.CONTRADICTED
            claim.confidence_score = 88.0
            claim.explanation = f"Contradicted by {contradict_count} reporting source(s)."
        elif contradict_count >= 1 and support_count >= 1:
            claim.status = VerificationStatus.MIXED
            claim.confidence_score = 75.0
            claim.explanation = f"Disputed claim with conflicting evidence ({support_count} supporting vs {contradict_count} contradicting)."
        elif support_count >= 2:
            claim.status = VerificationStatus.SUPPORTED
            claim.confidence_score = 92.0
            claim.explanation = f"Corroborated by {support_count} independent external sources."
        elif support_count == 1:
            claim.status = VerificationStatus.LIKELY_SUPPORTED
            claim.confidence_score = 72.0
            claim.explanation = "Supported by available reporting, but requires further secondary confirmation."
        else:
            claim.status = VerificationStatus.UNSUPPORTED
            claim.confidence_score = 45.0
            claim.explanation = "Mentioned in reporting but lacking authoritative validation."

        return claim
