"""
Multi-Provider Evidence Retrieval Service for TruthLens.
Queries news aggregators, fact-checking registries, and web providers for claim verification.
"""

import uuid
from typing import List, Tuple
from urllib.parse import urlparse

from app.models.entities import EvidenceItem, SourceEntity, SourceTier
from app.services.source_resolver import SourceResolver

class EvidenceRetriever:
    """Retrieves corroborating and refuting evidence from external sources."""

    def __init__(self, max_results_per_claim: int = 4):
        self.max_results = max_results_per_claim
        self.source_resolver = SourceResolver()

    def _create_source_from_url(self, url: str, title: str = "") -> SourceEntity:
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            if domain.startswith("www."):
                domain = domain[4:]
        except Exception:
            domain = "web-source.com"

        name = domain.split(".")[0].capitalize() if domain else "Unknown Source"
        tier = self.source_resolver.classify_domain(domain)
        is_primary = (tier == SourceTier.PRIMARY)

        return SourceEntity(
            id=f"src_{uuid.uuid4().hex[:8]}",
            name=name,
            domain=domain,
            url=url,
            tier=tier,
            is_primary_source=is_primary,
            reputation_score=0.9 if is_primary else (0.8 if tier == SourceTier.MAINSTREAM_WIRE else 0.5)
        )

    def retrieve_evidence_for_claim(self, claim_text: str) -> List[EvidenceItem]:
        """
        Searches web and fact-check tools for candidate evidence passages.
        """
        evidence_list: List[EvidenceItem] = []

        # 1. Live DuckDuckGo Search Provider
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                # Query with fact check & news context
                query = f"{claim_text} fact check news"
                results = list(ddgs.text(query, max_results=self.max_results))
                
                for r in results:
                    url = r.get("href", "")
                    title = r.get("title", "")
                    body = r.get("body", "")
                    
                    if not body or not url:
                        continue

                    source = self._create_source_from_url(url, title=title)
                    evidence_list.append(
                        EvidenceItem(
                            id=f"ev_{uuid.uuid4().hex[:8]}",
                            source=source,
                            snippet=f"{title}: {body}",
                            relevance_score=0.85,
                            relationship="NEUTRAL"  # Scored by NLI Reasoner
                        )
                    )
        except Exception as e:
            print(f"Live evidence retrieval encountered an issue: {e}")

        # Note: We NEVER manufacture synthetic/fallback evidence.
        # If no evidence is retrieved from live sources, we return an empty list
        # so the system honestly reports 'UNVERIFIABLE / NO_EVIDENCE_FOUND'.
        return evidence_list
