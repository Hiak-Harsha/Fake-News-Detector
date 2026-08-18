"""
Unit tests for the Source Intelligence & Provenance Engine.
"""

from app.services.source_resolver import SourceResolver
from app.models.entities import SourceTier

def test_domain_tier_classification():
    resolver = SourceResolver()
    assert resolver.classify_domain("cdc.gov") == SourceTier.GOVERNMENT
    assert resolver.classify_domain("nature.com") == SourceTier.SCIENTIFIC_PAPER
    assert resolver.classify_domain("reuters.com") == SourceTier.WIRE_SERVICE
    assert resolver.classify_domain("snopes.com") == SourceTier.FACT_CHECKER

def test_source_independence_duplicate_syndication():
    resolver = SourceResolver()
    # Identical wire text syndicated across 3 outlets
    snippet1 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."
    snippet2 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."
    snippet3 = "The treasury department announced a 2% cut to benchmark rates on Friday afternoon in London."

    score, clusters = resolver.calculate_source_independence([snippet1, snippet2, snippet3])
    # Heavy duplicate syndication should yield lower independence score
    assert score < 50.0
    assert clusters >= 1

def test_source_independence_diverse_reporting():
    resolver = SourceResolver()
    snippet1 = "Clinical findings published in The Lancet indicate high vaccine efficacy across cohort A."
    snippet2 = "Economic analysts predict inflation will cool significantly throughout the fourth fiscal quarter."

    score, clusters = resolver.calculate_source_independence([snippet1, snippet2])
    assert score >= 80.0
    assert clusters == 2
