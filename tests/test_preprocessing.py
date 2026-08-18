"""
Unit tests for text preprocessing.
"""

import pytest
from legacy.ml.preprocessing import clean_text

def test_clean_text_basic():
    text = "Scientists publish a NEW study regarding climate change!"
    cleaned = clean_text(text)
    # Stopwords like 'a' should be removed, lowercase enforced, punctuation stripped
    assert "scientists" in cleaned
    assert "publish" in cleaned
    assert "study" in cleaned
    assert "climate" in cleaned
    assert "!" not in cleaned

def test_clean_text_url_and_mentions():
    text = "Check out this link https://example.com/news and follow @NASA #SpaceDiscovery"
    cleaned = clean_text(text)
    assert "http" not in cleaned
    assert "example" not in cleaned
    assert "@" not in cleaned
    assert "#" not in cleaned

def test_clean_text_empty_and_none():
    assert clean_text("") == ""
    assert clean_text(None) == ""
    assert clean_text("   \n\t  ") == ""

def test_clean_text_numbers_and_html():
    text = "<p>Over 1,000,000 citizens voted today in the election.</p>"
    cleaned = clean_text(text)
    assert "<p>" not in cleaned
    assert "citizens" in cleaned
    assert "voted" in cleaned
    assert "today" in cleaned
    assert "election" in cleaned
