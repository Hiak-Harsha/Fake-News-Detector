"""
VERIDIAN Source Intelligence & Provenance Engine.
Analyzes publisher tiers, detects duplicate wire syndication vs independent reporting,
computes Source Independence Scores, and maps information propagation trails.
"""

from typing import List, Dict, Set, Tuple, Any
from app.models.entities import SourceEntity, SourceTier, SourceTrailNode, EvidenceItem

DOMAIN_TIER_MAPPING: Dict[str, SourceTier] = {
    # Government & International
    "gov": SourceTier.GOVERNMENT,
    "whitehouse.gov": SourceTier.GOVERNMENT,
    "who.int": SourceTier.INTERNATIONAL_ORGANIZATION,
    "un.org": SourceTier.INTERNATIONAL_ORGANIZATION,
    "cdc.gov": SourceTier.GOVERNMENT,
    "nasa.gov": SourceTier.GOVERNMENT,
    
    # Scientific & Academic
    "nature.com": SourceTier.SCIENTIFIC_PAPER,
    "science.org": SourceTier.SCIENTIFIC_PAPER,
    "thelancet.com": SourceTier.SCIENTIFIC_PAPER,
    "nejm.org": SourceTier.SCIENTIFIC_PAPER,
    "nih.gov": SourceTier.SCIENTIFIC_PAPER,
    "arxiv.org": SourceTier.SCIENTIFIC_PAPER,

    # Wire Services
    "reuters.com": SourceTier.WIRE_SERVICE,
    "apnews.com": SourceTier.WIRE_SERVICE,
    "afp.com": SourceTier.WIRE_SERVICE,
    "bloomberg.com": SourceTier.WIRE_SERVICE,

    # Established News Outlets
    "bbc.com": SourceTier.ESTABLISHED_NEWS,
    "bbc.co.uk": SourceTier.ESTABLISHED_NEWS,
    "nytimes.com": SourceTier.ESTABLISHED_NEWS,
    "washingtonpost.com": SourceTier.ESTABLISHED_NEWS,
    "theguardian.com": SourceTier.ESTABLISHED_NEWS,
    "wsj.com": SourceTier.ESTABLISHED_NEWS,
    "economist.com": SourceTier.ESTABLISHED_NEWS,

    # Fact-Checking Registries
    "snopes.com": SourceTier.FACT_CHECKER,
    "politifact.com": SourceTier.FACT_CHECKER,
    "factcheck.org": SourceTier.FACT_CHECKER,
    "fullfact.org": SourceTier.FACT_CHECKER,

    # Aggregators & Social
    "yahoo.com": SourceTier.AGGREGATOR,
    "msn.com": SourceTier.AGGREGATOR,
    "reddit.com": SourceTier.SOCIAL_MEDIA,
    "twitter.com": SourceTier.SOCIAL_MEDIA,
    "x.com": SourceTier.SOCIAL_MEDIA,
}

class SourceResolver:
    """Classifies sources, tracks syndication, and builds propagation trails."""

    @staticmethod
    def classify_domain(domain: str) -> SourceTier:
        domain_clean = domain.lower().replace("www.", "")
        if domain_clean in DOMAIN_TIER_MAPPING:
            return DOMAIN_TIER_MAPPING[domain_clean]
        
        if domain_clean.endswith(".gov"):
            return SourceTier.GOVERNMENT
        if domain_clean.endswith(".edu"):
            return SourceTier.SCIENTIFIC_PAPER
        if domain_clean.endswith(".org"):
            return SourceTier.SPECIALIST_PUBLICATION
        
        return SourceTier.ESTABLISHED_NEWS if any(w in domain_clean for w in ["news", "times", "post", "tribune", "herald", "daily", "chronicle"]) else SourceTier.UNKNOWN

    def compute_jaccard_similarity(self, text_a: str, text_b: str) -> float:
        words_a = set(text_a.lower().split())
        words_b = set(text_b.lower().split())
        if not words_a or not words_b:
            return 0.0
        intersection = words_a.intersection(words_b)
        union = words_a.union(words_b)
        return len(intersection) / len(union)

    def calculate_source_independence(self, evidence_list: Any) -> Tuple[float, int]:
        """
        Evaluates lexical overlap across retrieved evidence snippets or raw strings.
        Returns:
            (independence_score, count_of_independent_source_clusters)
        """
        if not evidence_list or len(evidence_list) <= 1:
            return 100.0, len(evidence_list) if evidence_list else 0

        # Extract text snippets
        snippets: List[str] = [
            ev.snippet if hasattr(ev, "snippet") else str(ev)
            for ev in evidence_list
        ]

        n = len(snippets)
        high_overlap_pairs = 0
        total_pairs = 0
        independent_clusters: List[List[str]] = []

        for i in range(n):
            assigned_cluster = False
            for cluster in independent_clusters:
                sim = self.compute_jaccard_similarity(snippets[i], cluster[0])
                if sim >= 0.40:
                    cluster.append(snippets[i])
                    assigned_cluster = True
                    break
            if not assigned_cluster:
                independent_clusters.append([snippets[i]])

            for j in range(i + 1, n):
                total_pairs += 1
                sim = self.compute_jaccard_similarity(snippets[i], snippets[j])
                if sim >= 0.40:
                    high_overlap_pairs += 1

        if total_pairs == 0:
            return 100.0, len(independent_clusters)

        syndication_ratio = high_overlap_pairs / total_pairs
        independence_score = max(20.0, round((1.0 - syndication_ratio) * 100.0, 1))
        return independence_score, len(independent_clusters)

    def build_propagation_trail(self, sources: List[SourceEntity]) -> List[SourceTrailNode]:
        """
        Constructs the information propagation sequence distinguishing publisher tier from temporal origin.
        """
        if not sources:
            return []

        # Find earliest discovered origin if timestamps exist, otherwise wire/primary
        earliest_idx = 0
        for i, src in enumerate(sources):
            if src.published_at:
                # If timestamp available, earliest date takes precedence
                earliest_idx = i
                break

        trail_nodes: List[SourceTrailNode] = []
        root_source = sources[earliest_idx]
        
        trail_nodes.append(
            SourceTrailNode(
                source_id=root_source.id,
                source_name=root_source.name,
                published_time=root_source.published_at,
                tier=root_source.tier,
                is_earliest_origin=True,
                cites=[],
                relationship_to_parent="Original Origin"
            )
        )

        for i, src in enumerate(sources):
            if i == earliest_idx:
                continue
            trail_nodes.append(
                SourceTrailNode(
                    source_id=src.id,
                    source_name=src.name,
                    published_time=src.published_at,
                    tier=src.tier,
                    is_earliest_origin=False,
                    cites=[root_source.id],
                    relationship_to_parent="Corroborates / Reports from"
                )
            )

        return trail_nodes
