"""
Unit tests for source intelligence, domain classification, and independence metrics.
"""

import pytest
from app.services.source_resolver import SourceResolver
from app.models.entities import SourceTier, SourceEntity

def test_domain_tier_classification():
    resolver = SourceResolver()
    assert resolver.classify_domain("cdc.gov") == SourceTier.PRIMARY
    assert resolver.classify_domain("who.int") == SourceTier.PRIMARY
    assert resolver.classify_domain("reuters.com") == SourceTier.MAINSTREAM_WIRE
    assert resolver.classify_domain("snopes.com") == SourceTier.FACT_CHECKER
    assert resolver.classify_domain("mysterious-conspiracy-blog.wordpress.com") == SourceTier.UNVERIFIED_BLOG

def test_source_independence_duplicate_syndication():
    resolver = SourceResolver()
    # Identical wire text syndicated across 3 outlets
    snippet1 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."
    snippet2 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."
    snippet3 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."

    score = resolver.calculate_source_independence([snippet1, snippet2, snippet3])
    # Heavy duplicate syndication should yield lower independence score
    assert score < 50.0

def test_source_independence_diverse_reporting():
    resolver = SourceResolver()
    snippet1 = "Clinical findings published in The Lancet indicate high vaccine efficacy across cohort A."
    snippet2 = "Economic analysts predict inflation will cool significantly throughout the fourth fiscal quarter."
    
    score = resolver.calculate_source_independence([snippet1, snippet2])
    assert score > 80.0
