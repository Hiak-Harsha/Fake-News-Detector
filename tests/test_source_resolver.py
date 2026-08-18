"""
Unit tests for VERIDIAN Source Intelligence, Provenance, & Temporal Chronology.
"""

from datetime import datetime, timezone
from app.services.source_resolver import SourceResolver
from app.models.entities import SourceTier, SourceEntity

def test_domain_tier_classification():
    resolver = SourceResolver()
    assert resolver.classify_domain("cdc.gov") == SourceTier.GOVERNMENT
    assert resolver.classify_domain("nature.com") == SourceTier.SCIENTIFIC_PAPER
    assert resolver.classify_domain("reuters.com") == SourceTier.WIRE_SERVICE
    assert resolver.classify_domain("snopes.com") == SourceTier.FACT_CHECKER

def test_date_parsing():
    resolver = SourceResolver()
    dt1 = resolver.parse_publication_date("2026-08-15T10:30:00Z")
    assert dt1 is not None
    assert dt1.year == 2026 and dt1.month == 8 and dt1.day == 15

    dt2 = resolver.parse_publication_date("14 Aug 2026")
    assert dt2 is not None
    assert dt2.day == 14

def test_provenance_earliest_origin_sorting():
    resolver = SourceResolver()
    src_recent = SourceEntity(id="s1", name="Blog", domain="blog.com", tier=SourceTier.UNKNOWN, published_at="2026-08-18")
    src_earliest = SourceEntity(id="s2", name="Primary Wire", domain="reuters.com", tier=SourceTier.WIRE_SERVICE, published_at="2026-08-12")
    src_middle = SourceEntity(id="s3", name="National News", domain="bbc.com", tier=SourceTier.ESTABLISHED_NEWS, published_at="2026-08-15")

    # Pass in shuffled order
    trail = resolver.build_provenance_trail([src_recent, src_earliest, src_middle], [])
    
    assert len(trail) == 3
    # Earliest discovered origin should be src_earliest (Aug 12)
    assert trail[0].source_name == "Primary Wire"
    assert trail[0].is_earliest_origin is True

def test_source_independence_duplicate_syndication():
    resolver = SourceResolver()
    snippet1 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."
    snippet2 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."
    snippet3 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."

    score, clusters = resolver.calculate_source_independence([snippet1, snippet2, snippet3])
    assert score < 50.0
    assert clusters == 1

def test_source_independence_diverse_reporting():
    resolver = SourceResolver()
    snippet1 = "Clinical findings published in The Lancet indicate high vaccine efficacy across cohort A."
    snippet2 = "Economic analysts predict inflation will cool significantly throughout the fourth fiscal quarter."

    score, clusters = resolver.calculate_source_independence([snippet1, snippet2])
    assert score >= 80.0
    assert clusters == 2
