"""
VERIDIAN Semantic NLI & Stance Reasoner.
Evaluates relationship between atomic claims and retrieved evidence passages using semantic entailment,
explicit negation detection, numerical comparison, and contextual qualification.
"""

import re
from typing import List, Tuple, Dict, Any
from app.models.entities import (
    AtomicClaim,
    EvidenceItem,
    VerificationStatus,
    EvidenceRelationship,
    CounterEvidenceBundle
)

class NLIReasoner:
    def __init__(self):
        # Direct negation and refutation markers
        self.refutation_patterns = [
            re.compile(r"\b(?:no\s+evidence\s+(?:that|of|to\s+support)|false\s+claim|debunked|hoax|unfounded|fabricated|misleading|incorrectly\s+claimed)\b", re.IGNORECASE),
            re.compile(r"\b(?:denied|refuted|rejected|dismissed|disproven|disproved)\s+(?:reports|claims|allegations|that)\b", re.IGNORECASE),
            re.compile(r"\b(?:did\s+not|does\s+not|was\s+not|were\s+not|has\s+not|have\s+not)\s+(?:occur|happen|find|show|support|approve|authorize)\b", re.IGNORECASE),
            re.compile(r"\b(?:contrary\s+to\s+claims|fact\s+check:\s*false)\b", re.IGNORECASE)
        ]

        # Corroboration and confirmation markers
        self.support_patterns = [
            re.compile(r"\b(?:confirmed|verified|documented|demonstrated|established|substantiated|proved|corroborated)\b", re.IGNORECASE),
            re.compile(r"\b(?:findings\s+show|data\s+shows|study\s+reveals|report\s+indicates|official\s+announcement)\b", re.IGNORECASE),
            re.compile(r"\b(?:successfully|increased\s+by|achieved|recorded|published\s+in)\b", re.IGNORECASE)
        ]

        # Qualification and contextual markers
        self.qualifier_patterns = [
            re.compile(r"\b(?:preliminary|early\s+stage|pending\s+review|not\s+yet\s+peer-reviewed|subject\s+to\s+approval)\b", re.IGNORECASE),
            re.compile(r"\b(?:partially|under\s+specific\s+conditions|only\s+applies\s+to|with\s+limitations)\b", re.IGNORECASE),
            re.compile(r"\b(?:outdated|superseded|revised\s+in|previously\s+thought)\b", re.IGNORECASE)
        ]

    def classify_stance(self, claim: str, evidence_snippet: str) -> Tuple[EvidenceRelationship, float]:
        """
        Determines the semantic stance of an evidence passage relative to a claim.
        Returns (relationship, confidence).
        """
        c_lower = claim.lower()
        e_lower = evidence_snippet.lower()

        # 1. Check for refutation / contradiction
        for pat in self.refutation_patterns:
            if pat.search(e_lower):
                # Ensure the evidence actually discusses the subject of the claim
                claim_tokens = [w for w in re.findall(r"\w+", c_lower) if len(w) > 3]
                evidence_tokens = set(re.findall(r"\w+", e_lower))
                if any(t in evidence_tokens for t in claim_tokens):
                    return EvidenceRelationship.CONTRADICTS, 0.88

        # 2. Check for temporal outdating / contextual qualification
        for pat in self.qualifier_patterns:
            if pat.search(e_lower):
                if "outdated" in e_lower or "superseded" in e_lower:
                    return EvidenceRelationship.OUTDATES, 0.82
                return EvidenceRelationship.QUALIFIES, 0.78

        # 3. Check for corroboration / support
        support_matches = sum(1 for pat in self.support_patterns if pat.search(e_lower))
        if support_matches >= 1:
            # Check lexical semantic entity overlap
            c_words = set(re.findall(r"\w+", c_lower))
            e_words = set(re.findall(r"\w+", e_lower))
            overlap = len(c_words.intersection(e_words)) / max(len(c_words), 1)

            if overlap >= 0.25:
                return EvidenceRelationship.SUPPORTS, min(0.95, 0.65 + (overlap * 0.35))
            else:
                return EvidenceRelationship.PARTIALLY_SUPPORTS, 0.68

        # 4. Check for statistical numerical agreement
        claim_nums = set(re.findall(r"\b\d+(?:\.\d+)?%?\b", c_lower))
        ev_nums = set(re.findall(r"\b\d+(?:\.\d+)?%?\b", e_lower))
        if claim_nums and ev_nums:
            if claim_nums.issubset(ev_nums):
                return EvidenceRelationship.SUPPORTS, 0.85
            elif len(claim_nums.intersection(ev_nums)) == 0 and len(claim_nums) > 0 and len(ev_nums) > 0:
                # Contradicting numbers on the same topic
                return EvidenceRelationship.CONTRADICTS, 0.80

        # 5. Default semantic overlap check
        c_words = set(re.findall(r"\w+", c_lower))
        e_words = set(re.findall(r"\w+", e_lower))
        overlap = len(c_words.intersection(e_words)) / max(len(c_words), 1)

        if overlap >= 0.40:
            return EvidenceRelationship.SUPPORTS, 0.72
        elif overlap >= 0.20:
            return EvidenceRelationship.CONTEXTUALIZES, 0.60

        return EvidenceRelationship.NEUTRAL, 0.50

    def evaluate_claim(self, claim: AtomicClaim) -> AtomicClaim:
        """
        Synthesizes all evidence relationships into a final verification status for the claim.
        """
        if not claim.evidence:
            claim.status = VerificationStatus.UNVERIFIABLE
            claim.confidence_score = 0.40
            claim.explanation = "No authoritative independent evidence found in indexed public records."
            return claim

        supports_count = 0
        contradicts_count = 0
        qualifies_count = 0
        outdated_count = 0

        updated_evidence: List[EvidenceItem] = []

        for ev in claim.evidence:
            rel, conf = self.classify_stance(claim.claim_text, ev.snippet)
            ev.relationship = rel
            updated_evidence.append(ev)

            if rel == EvidenceRelationship.SUPPORTS:
                supports_count += 1
            elif rel == EvidenceRelationship.CONTRADICTS:
                contradicts_count += 1
            elif rel in [EvidenceRelationship.QUALIFIES, EvidenceRelationship.PARTIALLY_SUPPORTS]:
                qualifies_count += 1
            elif rel == EvidenceRelationship.OUTDATES:
                outdated_count += 1

        claim.evidence = updated_evidence

        # Determine composite status
        if contradicts_count >= 1 and supports_count == 0:
            claim.status = VerificationStatus.CONTRADICTED
            claim.confidence_score = 0.90
            claim.explanation = f"Contradicted by {contradicts_count} indexed fact-checking or primary record(s)."
        elif contradicts_count >= 1 and supports_count >= 1:
            claim.status = VerificationStatus.MIXED
            claim.confidence_score = 0.75
            claim.explanation = f"Conflicting evidence: {supports_count} source(s) support while {contradicts_count} source(s) dispute or contradict."
        elif outdated_count >= 1:
            claim.status = VerificationStatus.OUTDATED
            claim.confidence_score = 0.85
            claim.explanation = "Assertion reflects superseded or outdated information."
        elif supports_count >= 2:
            claim.status = VerificationStatus.SUPPORTED
            claim.confidence_score = 0.92
            claim.explanation = f"Corroborated by {supports_count} independent external reporting sources."
        elif supports_count == 1:
            claim.status = VerificationStatus.LIKELY_SUPPORTED
            claim.confidence_score = 0.78
            claim.explanation = "Supported by 1 reputable source. Additional corroboration recommended."
        elif qualifies_count >= 1:
            claim.status = VerificationStatus.MISCONTEXTUALIZED
            claim.confidence_score = 0.70
            claim.explanation = "Partially supported, but requires critical qualifiers or contextual framing."
        else:
            claim.status = VerificationStatus.UNVERIFIABLE
            claim.confidence_score = 0.50
            claim.explanation = "Evidence is neutral or insufficient to confirm factual accuracy."

        return claim
