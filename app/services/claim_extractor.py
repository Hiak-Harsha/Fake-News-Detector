"""
Atomic Claim Extraction Service for TruthLens.
Decomposes complex paragraphs into atomic, testable, and verifiable factual propositions.
"""

import re
import uuid
from typing import List
from app.models.entities import AtomicClaim, VerificationStatus

# Filler & non-factual rhetorical sentence patterns to ignore
NON_FACTUAL_PATTERNS = [
    r'^(click here|share this|subscribe|read more|like and subscribe|follow us)',
    r'^(you won\'t believe|what happens next|doctors hate him)',
    r'^(in conclusion|thank you for reading|stay tuned)',
    r'^(warning|alert|breaking|shocking)[:!]*$'
]

TEMPORAL_MARKERS = [
    "yesterday", "today", "tomorrow", "last week", "last month", "last year",
    "in 2026", "in 2025", "in 2024", "in 2023", "recently", "this morning", "on monday",
    "on tuesday", "on wednesday", "on thursday", "on friday", "on saturday", "on sunday"
]

class ClaimExtractor:
    """Extracts verifiable atomic claims from unstructured news text."""

    def __init__(self, min_claim_words: int = 5, max_claims: int = 8):
        self.min_claim_words = min_claim_words
        self.max_claims = max_claims

    def _extract_temporal_scope(self, sentence: str) -> str:
        lower = sentence.lower()
        for marker in TEMPORAL_MARKERS:
            if marker in lower:
                return marker
        # Year regex pattern
        year_match = re.search(r'\b(19\d\d|20\d\d)\b', sentence)
        if year_match:
            return year_match.group(1)
        return "Unspecified / Recent"

    def _extract_subject_and_predicate(self, sentence: str) -> tuple[str, str, str]:
        """Heuristic shallow subject-verb-object decomposition."""
        words = sentence.split()
        if len(words) < 3:
            return "General", "States", sentence
            
        # Common entity starter heuristics
        subject = " ".join(words[:2])
        predicate = " ".join(words[2:4]) if len(words) >= 4 else words[2]
        obj = " ".join(words[4:]) if len(words) > 4 else ""
        return subject, predicate, obj

    def extract_claims(self, text: str) -> List[AtomicClaim]:
        """
        Splits text into candidate sentences and filters for verifiable propositions.
        """
        if not text or not text.strip():
            return []

        # Sentence segmentation
        raw_sentences = [
            s.strip()
            for s in re.split(r'(?<=[.!?])\s+', text)
            if len(s.strip()) > 0
        ]

        claims: List[AtomicClaim] = []
        
        for sentence in raw_sentences:
            words = sentence.split()
            if len(words) < self.min_claim_words:
                continue

            # Check if sentence is merely a generic rhetorical callout
            lower_s = sentence.lower()
            if any(re.search(pat, lower_s) for pat in NON_FACTUAL_PATTERNS):
                continue

            subj, pred, obj = self._extract_subject_and_predicate(sentence)
            time_scope = self._extract_temporal_scope(sentence)

            claim = AtomicClaim(
                id=f"claim_{uuid.uuid4().hex[:8]}",
                claim_text=sentence,
                subject=subj,
                predicate=pred,
                object_or_value=obj,
                time_scope=time_scope,
                status=VerificationStatus.UNVERIFIABLE,
                confidence_score=0.0,
                evidence=[],
                explanation="Pending evidence retrieval and cross-source verification."
            )
            claims.append(claim)

            if len(claims) >= self.max_claims:
                break

        # Fallback: if entire text is a single punchy statement that didn't split
        if not claims and len(text.split()) >= 3:
            claims.append(
                AtomicClaim(
                    id=f"claim_{uuid.uuid4().hex[:8]}",
                    claim_text=text.strip(),
                    subject="Submitted Claim",
                    predicate="Asserts",
                    object_or_value=text.strip(),
                    time_scope=self._extract_temporal_scope(text),
                    status=VerificationStatus.UNVERIFIABLE,
                    confidence_score=0.0,
                    evidence=[]
                )
            )

        return claims
