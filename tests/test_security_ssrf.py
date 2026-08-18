"""
Security tests for SSRF and input boundaries in VERIDIAN.
"""

from app.services.url_extractor import URLExtractor

def test_ssrf_blocks_localhost():
    extractor = URLExtractor()
    assert extractor.is_safe_url("http://localhost:8000/secret") is False
    assert extractor.is_safe_url("http://127.0.0.1/admin") is False
    assert extractor.is_safe_url("http://0.0.0.0:3000") is False

def test_ssrf_blocks_cloud_metadata():
    extractor = URLExtractor()
    assert extractor.is_safe_url("http://169.254.169.254/latest/meta-data") is False
    assert extractor.is_safe_url("http://metadata.google.internal/computeMetadata/v1") is False

def test_ssrf_allows_public_https():
    extractor = URLExtractor()
    assert extractor.is_safe_url("https://www.nature.com/articles/d41586-024-00001") is True
    assert extractor.is_safe_url("https://reuters.com/world") is True
