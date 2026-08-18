"""
Source Intelligence & Provenance Engine for TruthLens.
Classifies publisher credibility tiers, detects syndicated duplicates,
calculates source independence, and models information propagation.
"""

from urllib.parse import urlparse
from typing import List, Dict, Set, Tuple
import re

from app.models.entities import SourceEntity, SourceTier, SourceTrailNode

# Known authoritative domain classifications
PRIMARY_DOMAINS = {
    "gov", "edu", "who.int", "cdc.gov", "nasa.gov", "nih.gov", "un.org",
    "nature.com", "science.org", "thelancet.com", "nejm.org", "pnas.org"
}

WIRE_DOMAINS = {
    "reuters.com", "apnews.com", "afp.com", "bbc.com", "bbc.co.uk",
    "bloomberg.com", "wsj.com", "nytimes.com", "theguardian.com",
    "thehindu.com", "ndtv.com", "indianexpress.com", "washingtonpost.com"
}

FACT_CHECK_DOMAINS = {
    "snopes.com", "politifact.com", "factcheck.org", "fullfact.org",
    "leadstories.com", "altnews.in", "boomlive.in", "checkyourfact.com"
}

class SourceResolver:
    """Classifies sources, detects duplicate syndication, and builds propagation trees."""

    @staticmethod
    def classify_domain(domain: str) -> SourceTier:
        domain = domain.lower().strip()
        if domain.startswith("www."):
            domain = domain[4:]

        # Check TLD or exact domain match
        if any(domain.endswith(f".{tld}") or domain == tld for tld in PRIMARY_DOMAINS):
            return SourceTier.PRIMARY
        if any(domain == d or domain.endswith(f".{d}") for d in FACT_CHECK_DOMAINS):
            return SourceTier.FACT_CHECKER
        if any(domain == d or domain.endswith(f".{d}") for d in WIRE_DOMAINS):
            return SourceTier.MAINSTREAM_WIRE
        if any(term in domain for term in ["news", "times", "post", "tribune", "gazette", "daily"]):
            return SourceTier.REGIONAL_NEWS
        if any(term in domain for term in ["blog", "wordpress", "buzz", "viral", "secret", "truth"]):
            return SourceTier.UNVERIFIED_BLOG

        return SourceTier.REGIONAL_NEWS

    @staticmethod
    def compute_snippet_similarity(text1: str, text2: str) -> float:
        """Calculates token Jaccard similarity to detect duplicate reporting / syndication."""
        tokens1 = set(re.findall(r'\b[a-zA-Z]{3,}\b', text1.lower()))
        tokens2 = set(re.findall(r'\b[a-zA-Z]{3,}\b', text2.lower()))
        if not tokens1 or not tokens2:
            return 0.0
        intersection = len(tokens1.intersection(tokens2))
        union = len(tokens1.union(tokens2))
        return intersection / union if union > 0 else 0.0

    def calculate_source_independence(self, evidence_snippets: List[str]) -> float:
        """
        Calculates the percentage of independent evidence vs duplicate syndicated copies.
        Returns a score from 0.0 to 100.0.
        """
        n = len(evidence_snippets)
        if n <= 1:
            return 100.0

        syndication_pairs = 0
        total_pairs = 0

        for i in range(n):
            for j in range(i + 1, n):
                total_pairs += 1
                sim = self.compute_snippet_similarity(evidence_snippets[i], evidence_snippets[j])
                if sim >= 0.55:  # Over 55% lexical overlap indicates copy-paste / wire syndication
                    syndication_pairs += 1

        if total_pairs == 0:
            return 100.0

        duplicate_ratio = syndication_pairs / total_pairs
        independence_score = max(10.0, (1.0 - (duplicate_ratio * 0.8)) * 100.0)
        return round(independence_score, 1)

    def build_source_trail(self, sources: List[SourceEntity]) -> List[SourceTrailNode]:
        """
        Reconstructs the chronological or hierarchical propagation flow.
        """
        if not sources:
            return []

        # Sort sources by primary tier first, then mainstream wire, then others
        tier_priority = {
            SourceTier.PRIMARY: 0,
            SourceTier.FACT_CHECKER: 1,
            SourceTier.MAINSTREAM_WIRE: 2,
            SourceTier.REGIONAL_NEWS: 3,
            SourceTier.AGGREGATOR: 4,
            SourceTier.UNVERIFIED_BLOG: 5
        }

        sorted_sources = sorted(sources, key=lambda s: tier_priority.get(s.tier, 9))
        trail: List[SourceTrailNode] = []

        root_id = sorted_sources[0].id if sorted_sources else None

        for idx, src in enumerate(sorted_sources):
            is_root = (idx == 0)
            cites = [root_id] if not is_root and root_id else []
            trail.append(
                SourceTrailNode(
                    source_id=src.id,
                    source_name=src.name,
                    published_time=src.published_at,
                    tier=src.tier,
                    is_root=is_root,
                    cites=cites
                )
            )

        return trail
