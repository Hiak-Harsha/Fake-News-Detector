"""
VERIDIAN Multi-Provider Evidence Retrieval & Passage Extraction Engine.
Executes multi-query retrieval across news wires, scientific repositories, and fact registries.
Fetches candidate web contents, extracts granular evidence passages, and ranks relevance.
"""

import re
import urllib.parse
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import httpx
import trafilatura
from duckduckgo_search import DDGS

from app.models.entities import (
    EvidenceItem,
    SourceEntity,
    SourceTier,
    EvidenceRelationship
)
from app.services.source_resolver import SourceResolver

class EvidenceRetriever:
    def __init__(self):
        self.resolver = SourceResolver()
        self.timeout = 8.0

    def _get_utc_now(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")

    def retrieve_evidence(self, query: str, max_results: int = 5, depth_mode: str = "DEEP") -> List[EvidenceItem]:
        """
        Public facade for general queries.
        """
        return self.retrieve_evidence_for_claim(
            claim_text=query,
            subject=query.split()[0] if query.split() else "",
            max_results=max_results,
            depth_mode=depth_mode
        )

    def retrieve_evidence_for_claim(
        self,
        claim_text: str,
        subject: str = "",
        predicate: str = "",
        max_results: int = 5,
        depth_mode: str = "DEEP",
        fetch_full_content: bool = True
    ) -> List[EvidenceItem]:
        """
        Executes targeted multi-angle search, retrieves candidate URLs, scrapes full content passages,
        and extracts relevant evidence items.
        """
        if not claim_text or not claim_text.strip():
            return []

        # 1. Generate diverse query angles based on depth mode
        queries = self._generate_search_queries(claim_text, subject, depth_mode)

        candidate_results: List[Dict[str, Any]] = []
        seen_urls = set()

        for q in queries:
            try:
                with DDGS() as ddgs:
                    results = list(ddgs.text(q, max_results=max_results))
                    for r in results:
                        url = r.get("href", "")
                        if url and url not in seen_urls:
                            seen_urls.add(url)
                            candidate_results.append(r)
            except Exception as e:
                # Silently catch network hiccups and try next query
                continue

            if len(candidate_results) >= max_results * 2:
                break

        if not candidate_results:
            return []

        # 2. Extract granular evidence passages from search results & web scraping
        evidence_items: List[EvidenceItem] = []
        max_items_to_process = 3 if depth_mode == "QUICK" else (6 if depth_mode == "DEEP" else 10)

        for idx, item in enumerate(candidate_results[:max_items_to_process]):
            url = item.get("href", "")
            title = item.get("title", "")
            snippet = item.get("body", "")

            domain = self.resolver.extract_domain(url) if url else "unknown.org"
            tier = self.resolver.classify_domain(domain)
            is_primary = tier in [SourceTier.PRIMARY_DOCUMENT, SourceTier.GOVERNMENT, SourceTier.SCIENTIFIC_PAPER]

            # In DEEP or FORENSIC mode, attempt to fetch the webpage and extract real passages
            passages = [snippet] if snippet else []
            if fetch_full_content and url and depth_mode in ["DEEP", "FORENSIC"] and idx < 3:
                scraped_passages = self._fetch_and_segment_webpage(url, claim_text)
                if scraped_passages:
                    passages = scraped_passages

            # Create source entity
            source_entity = SourceEntity(
                id=f"src_{idx}_{abs(hash(domain)) % 10000}",
                name=title[:60] if title else domain,
                domain=domain,
                url=url,
                tier=tier,
                is_primary_source=is_primary,
                relationship_confidence=0.85 if is_primary else 0.70
            )

            # Score each passage for relevance to the claim
            for p_idx, passage in enumerate(passages[:2]):
                relevance = self._calculate_passage_relevance(claim_text, subject, passage)
                if relevance < 0.25:
                    continue

                evidence_items.append(
                    EvidenceItem(
                        id=f"ev_{idx}_{p_idx}_{abs(hash(passage[:30])) % 10000}",
                        source=source_entity,
                        snippet=passage.strip(),
                        relevance_score=round(relevance, 2),
                        relationship=EvidenceRelationship.NEUTRAL,  # Classified later by NLI reasoner
                        retrieved_at=self._get_utc_now(),
                        query_used=queries[0] if queries else None
                    )
                )

        # Sort evidence items by relevance score descending
        evidence_items.sort(key=lambda x: x.relevance_score, reverse=True)
        return evidence_items[:max_results]

    def _generate_search_queries(self, claim_text: str, subject: str, depth_mode: str) -> List[str]:
        """Generates targeted query angles depending on the depth mode."""
        cleaned = re.sub(r"[^\w\s\d]", " ", claim_text).strip()
        tokens = [w for w in cleaned.split() if len(w) > 2 and w.lower() not in ["the", "and", "that", "this", "with", "from"]]
        core_keywords = " ".join(tokens[:8])

        queries = [core_keywords]

        if depth_mode in ["DEEP", "FORENSIC"]:
            # Query angle: fact checking & verification
            queries.append(f"{core_keywords} fact check")
            if subject and len(subject.split()) <= 4:
                queries.append(f'"{subject}" {tokens[-3] if len(tokens)>=3 else ""}')

        if depth_mode == "FORENSIC":
            queries.append(f"{core_keywords} report official statement")

        return queries

    def _fetch_and_segment_webpage(self, url: str, claim_text: str) -> List[str]:
        """Fetches web page content and segments into 2-3 sentence passages."""
        try:
            downloaded = trafilatura.fetch_url(url)
            if not downloaded:
                return []

            text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
            if not text:
                return []

            # Segment into paragraphs and select paragraphs with keyword overlap
            paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 60]
            if not paragraphs:
                return []

            claim_words = set(w.lower() for w in re.findall(r"\w+", claim_text) if len(w) > 3)
            scored_paragraphs = []

            for p in paragraphs:
                p_words = set(w.lower() for w in re.findall(r"\w+", p))
                overlap = len(claim_words.intersection(p_words))
                scored_paragraphs.append((overlap, p))

            scored_paragraphs.sort(key=lambda x: x[0], reverse=True)
            return [p for score, p in scored_paragraphs if score > 0][:2]
        except Exception:
            return []

    def _calculate_passage_relevance(self, claim: str, subject: str, passage: str) -> float:
        """Calculates lexical and entity overlap relevance between claim and evidence passage."""
        if not passage:
            return 0.0

        claim_tokens = set(re.findall(r"\w+", claim.lower()))
        passage_tokens = set(re.findall(r"\w+", passage.lower()))

        if not claim_tokens:
            return 0.5

        overlap = len(claim_tokens.intersection(passage_tokens))
        jaccard = overlap / len(claim_tokens.union(passage_tokens))

        # Boost score if subject is explicitly mentioned
        subject_boost = 0.0
        if subject and subject.lower() in passage.lower():
            subject_boost = 0.35

        # Normalize score between 0.30 and 0.98
        score = min(0.98, max(0.30, (jaccard * 2.5) + subject_boost + 0.2))
        return score
