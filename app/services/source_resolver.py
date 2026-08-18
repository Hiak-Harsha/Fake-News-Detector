"""
VERIDIAN Source Intelligence & Provenance Engine.
Classifies institutional publisher credibility tiers, computes lexical Jaccard Source Independence,
sorts true publication chronology, and constructs information propagation trees.
"""

import re
import urllib.parse
from datetime import datetime, timezone
from typing import List, Dict, Tuple, Optional, Set, Any
from app.models.entities import (
    SourceEntity,
    SourceTier,
    SourceTrailNode,
    TimelineEvent,
    EvidenceItem
)

class SourceResolver:
    def __init__(self):
        # Curated domain classification maps
        self.government_tld = [".gov", ".mil", ".gov.uk", ".gov.in", ".europa.eu", ".who.int", ".un.org", ".nih.gov", ".cdc.gov", ".nasa.gov"]
        self.scientific_domains = ["nature.com", "science.org", "thelancet.com", "cell.com", "nejm.org", "pnas.org", "arxiv.org", "biorxiv.org"]
        self.wire_domains = ["reuters.com", "apnews.com", "afp.com", "bloomberg.com", "upi.com"]
        self.established_news = ["nytimes.com", "washingtonpost.com", "bbc.com", "bbc.co.uk", "theguardian.com", "wsj.com", "ft.com", "economist.com", "aljazeera.com"]
        self.fact_checkers = ["snopes.com", "factcheck.org", "politifact.com", "fullfact.org", "leadstories.com", "afpfactcheck.com"]
        self.aggregators = ["msn.com", "yahoo.com", "news.google.com", "reddit.com", "medium.com", "substack.com"]

    def extract_domain(self, url: str) -> str:
        """Extracts cleaned base domain from URL."""
        if not url:
            return "unknown"
        try:
            parsed = urllib.parse.urlparse(url)
            netloc = parsed.netloc.lower()
            if netloc.startswith("www."):
                netloc = netloc[4:]
            return netloc or "unknown"
        except Exception:
            return "unknown"

    def classify_domain(self, domain: str) -> SourceTier:
        """Assigns an institutional publisher tier to a domain."""
        domain = domain.lower().strip()

        # 1. Government & International
        if any(domain.endswith(tld) for tld in self.government_tld):
            return SourceTier.GOVERNMENT

        # 2. Peer-reviewed Scientific Repositories
        if any(d in domain for d in self.scientific_domains):
            return SourceTier.SCIENTIFIC_PAPER

        # 3. Mainstream Wire Agencies
        if any(d in domain for d in self.wire_domains):
            return SourceTier.WIRE_SERVICE

        # 4. Certified Fact-Check Registries
        if any(d in domain for d in self.fact_checkers):
            return SourceTier.FACT_CHECKER

        # 5. Established International & National News
        if any(d in domain for d in self.established_news):
            return SourceTier.ESTABLISHED_NEWS

        # 6. Aggregators / Platforms
        if any(d in domain for d in self.aggregators):
            return SourceTier.AGGREGATOR

        return SourceTier.UNKNOWN

    def parse_publication_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parses various date formats into a standard datetime object."""
        if not date_str or not date_str.strip():
            return None

        date_str = date_str.strip()
        # ISO format: 2026-08-18T10:00:00Z
        for fmt in [
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%d %H:%M:%SZ",
            "%Y-%m-%d",
            "%d %b %Y",
            "%B %d, %Y",
            "%b %d, %Y"
        ]:
            try:
                return datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)
            except ValueError:
                continue

        # Regex fallback for year-month-day
        match = re.search(r"(\d{4})-(\d{2})-(\d{2})", date_str)
        if match:
            try:
                return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)), tzinfo=timezone.utc)
            except Exception:
                pass

        return None

    def calculate_source_independence(
        self,
        evidence_items: List[Any]
    ) -> Tuple[float, int]:
        """
        Calculates a Source Independence Score (0-100%) by clustering text snippets
        with Jaccard similarity to detect duplicate syndicated wire copy vs distinct newsrooms.
        """
        if not evidence_items:
            return 100.0, 0

        # Extract text snippets
        snippets: List[str] = []
        for item in evidence_items:
            if isinstance(item, str):
                snippets.append(item)
            elif hasattr(item, "snippet"):
                snippets.append(item.snippet)

        if len(snippets) <= 1:
            return 100.0, len(snippets)

        clusters: List[List[str]] = []

        for snippet in snippets:
            tokens = set(re.findall(r"\w+", snippet.lower()))
            if not tokens:
                continue

            matched_cluster = False
            for cluster in clusters:
                cluster_tokens = set(re.findall(r"\w+", cluster[0].lower()))
                union = len(tokens.union(cluster_tokens))
                jaccard = len(tokens.intersection(cluster_tokens)) / union if union > 0 else 0

                if jaccard > 0.45:  # High textual similarity indicating syndicated copy
                    cluster.append(snippet)
                    matched_cluster = True
                    break

            if not matched_cluster:
                clusters.append([snippet])

        num_clusters = max(len(clusters), 1)
        total_items = len(snippets)

        # Independence ratio: distinct clusters / total reporting outlets
        ratio = num_clusters / total_items
        independence_score = round(min(100.0, max(20.0, ratio * 100.0)), 1)

        return independence_score, num_clusters

    def build_provenance_trail(
        self,
        sources: List[SourceEntity],
        evidence_items: List[EvidenceItem]
    ) -> List[SourceTrailNode]:
        """
        Constructs a structured information propagation sequence:
        1. Sorts sources chronologically by parsed publication date.
        2. Identifies the true earliest discovered origin.
        3. Identifies downstream citations and syndications.
        """
        if not sources:
            return []

        # Sort sources: ones with known parsed dates come first in chronological order
        dated_sources: List[Tuple[Optional[datetime], SourceEntity]] = []
        for src in sources:
            dt = self.parse_publication_date(src.published_at)
            dated_sources.append((dt, src))

        # Sort: valid datetimes sorted ascending, None dates placed afterwards
        dated_sources.sort(key=lambda x: (x[0] is None, x[0] or datetime.max.replace(tzinfo=timezone.utc)))

        trail: List[SourceTrailNode] = []
        root_source = dated_sources[0][1]

        for idx, (dt, src) in enumerate(dated_sources):
            is_earliest = (idx == 0)
            src.is_earliest_discovered_origin = is_earliest

            # Determine relationship
            if is_earliest:
                rel = "Earliest Discovered Origin"
                cites = []
            elif src.tier in [SourceTier.GOVERNMENT, SourceTier.PRIMARY_DOCUMENT, SourceTier.SCIENTIFIC_PAPER]:
                rel = "Independent Institutional Record"
                cites = []
            elif src.tier == SourceTier.WIRE_SERVICE:
                rel = f"Wire Syndication / Corroboration of {root_source.name}"
                cites = [root_source.name]
            else:
                rel = f"Secondary Reporting citing {root_source.name}"
                cites = [root_source.name]

            trail.append(
                SourceTrailNode(
                    source_id=src.id,
                    source_name=src.name,
                    published_time=src.published_at or (dt.strftime("%d %b %Y") if dt else "Recent"),
                    tier=src.tier,
                    is_earliest_origin=is_earliest,
                    cites=cites,
                    relationship_to_parent=rel
                )
            )

        return trail
