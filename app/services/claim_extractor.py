"""
VERIDIAN Semantic Claim Decomposition Engine.
Decomposes unstructured multi-sentence articles and assertions into isolated atomic factual claims
with explicit subject, predicate, object, temporal scope, and attribution boundaries.
"""

import re
from typing import List, Tuple, Optional
from app.models.entities import AtomicClaim, VerificationStatus

class ClaimExtractor:
    def __init__(self):
        # Attribution prefix patterns (e.g. "Scientists reported that...", "According to WHO, ...")
        self.attribution_patterns = [
            re.compile(r"^(?:according\s+to\s+([^,]+),\s*)", re.IGNORECASE),
            re.compile(r"^([^,]+?)\s+(?:announced|stated|reported|confirmed|declared|published|revealed|warned|claimed)\s+that\s+", re.IGNORECASE),
            re.compile(r"^documents\s+released\s+by\s+([^,]+?)\s+show\s+that\s+", re.IGNORECASE),
        ]

        # Temporal indicators
        self.temporal_pattern = re.compile(
            r"\b(?:in\s+(?:19\d\d|20\d\d)|on\s+(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|"
            r"(?:this\s+year|last\s+quarter|recently|in\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)))\b",
            re.IGNORECASE
        )

        # Non-factual / sensational clickbait phrases to discard
        self.noise_keywords = [
            "click here", "doctors hate", "share this", "you won't believe",
            "must read", "secret revealed", "retweet", "watch this video",
            "shocking!", "unbelievable!"
        ]

        # Common auxiliary / modal verbs
        self.verb_markers = [
            "has confirmed", "have confirmed", "confirmed",
            "has announced", "have announced", "announced",
            "has discovered", "have discovered", "discovered",
            "has published", "have published", "published",
            "increased", "decreased", "surpassed", "dropped", "rose", "improved",
            "is developing", "are developing", "developed",
            "approved", "banned", "authorized", "rejected",
            "is causing", "causes", "caused",
            "shows", "demonstrates", "exceeded", "generated", "invested",
            "achieves", "achieved",
            "was", "were", "is", "are"
        ]

    def extract_atomic_claims(self, text: str) -> List[AtomicClaim]:
        """
        Decomposes input text into discrete, testable atomic proposition claims.
        """
        if not text or not text.strip():
            return []

        cleaned = text.strip()
        sentence_candidates = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'‘“])", cleaned)
        if len(sentence_candidates) == 1:
            sentence_candidates = [s.strip() for s in re.split(r"[\n;]+", cleaned) if s.strip()]

        claims: List[AtomicClaim] = []
        claim_idx = 1

        for sentence in sentence_candidates:
            s_clean = sentence.strip()
            if len(s_clean) < 15:
                continue

            # Skip noise / clickbait commands
            s_lower = s_clean.lower()
            if any(k in s_lower for k in self.noise_keywords):
                continue

            parsed_claim = self._parse_semantic_components(s_clean, claim_idx)
            if parsed_claim:
                claims.append(parsed_claim)
                claim_idx += 1

        # Fallback if no structured sentence produced
        if not claims and cleaned:
            claims.append(
                AtomicClaim(
                    id="claim_1",
                    claim_text=cleaned[:200],
                    subject="Input proposition",
                    predicate="asserts",
                    object_or_value=cleaned[:200],
                    time_scope="Current",
                    status=VerificationStatus.UNVERIFIABLE,
                    confidence_score=0.5,
                    explanation="Raw input proposition identified for external fact verification.",
                    what_could_change_this=["Access to verified primary documentation."]
                )
            )

        return claims

    def _parse_semantic_components(self, sentence: str, index: int) -> Optional[AtomicClaim]:
        """
        Extracts subject, predicate, object, attribution, and time scope from a sentence.
        """
        working_text = sentence.strip().rstrip(".!?")
        attributed_to = None

        # Check for attribution prefix
        for pattern in self.attribution_patterns:
            match = pattern.search(working_text)
            if match:
                attributed_to = match.group(1) if match.groups() else "Reported Source"
                working_text = working_text[match.end():].strip()
                break

        # Extract temporal scope
        time_scope = "Recent"
        time_match = self.temporal_pattern.search(working_text)
        if time_match:
            time_scope = time_match.group(0).strip()

        # Semantic Subject-Verb-Object splitting using verb markers
        subject = ""
        predicate = ""
        object_val = ""

        # Find best matching verb anchor
        for marker in sorted(self.verb_markers, key=len, reverse=True):
            pattern = re.compile(rf"\b{re.escape(marker)}\b", re.IGNORECASE)
            match = pattern.search(working_text)
            if match:
                marker_pos = match.start()
                predicate = match.group(0)
                subject = working_text[:marker_pos].strip()
                object_val = working_text[match.end():].strip()
                break

        # Fallback if no specific verb marker matched
        if not subject or not object_val:
            tokens = working_text.split()
            if len(tokens) >= 3:
                split_idx = min(3, max(1, len(tokens) // 3))
                subject = " ".join(tokens[:split_idx])
                predicate = " ".join(tokens[split_idx:split_idx+2])
                object_val = " ".join(tokens[split_idx+2:])
            else:
                subject = working_text
                predicate = "states"
                object_val = working_text

        # Clean punctuation from subject/predicate
        subject = subject.strip(" ,;:-")
        predicate = predicate.strip(" ,;:-")
        object_val = object_val.strip(" ,;:-")

        if not subject:
            subject = attributed_to or "Assertion"

        full_text = sentence.strip()

        return AtomicClaim(
            id=f"claim_{index}",
            claim_text=full_text,
            subject=subject,
            predicate=predicate,
            object_or_value=object_val if object_val else None,
            time_scope=time_scope,
            status=VerificationStatus.UNRESOLVED,
            confidence_score=0.5,
            explanation=f"Isolated factual proposition concerning '{subject}' ({predicate}). Requires external source corroboration.",
            what_could_change_this=[
                f"Release of primary records from {subject} or official oversight entities.",
                "Direct replication or confirmation by independent wire agencies."
            ]
        )
