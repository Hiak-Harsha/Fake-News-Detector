"""
URL Ingestion and Web Article Extractor for TruthLens.
Extracts title, clean body content, author, publication date, and domain metadata.
"""

from urllib.parse import urlparse
from typing import Dict, Any, Optional
import re

class URLExtractor:
    """Extracts article content and metadata from public web URLs."""

    @staticmethod
    def extract_domain(url: str) -> str:
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            if domain.startswith("www."):
                domain = domain[4:]
            return domain
        except Exception:
            return "unknown-source.com"

    def fetch_and_extract(self, url: str) -> Dict[str, Any]:
        """
        Fetches webpage content and extracts structured article text and metadata.
        """
        domain = self.extract_domain(url)
        title = ""
        text = ""
        author = None
        date = None

        try:
            import trafilatura
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                text = trafilatura.extract(
                    downloaded,
                    include_comments=False,
                    include_tables=True,
                    no_fallback=False
                ) or ""
                metadata = trafilatura.extract_metadata(downloaded)
                if metadata:
                    title = metadata.title or ""
                    author = metadata.author
                    date = metadata.date
        except Exception as e:
            print(f"Trafilatura extraction failed for {url}: {e}")

        # Fallback if trafilatura did not extract clean text
        if not text.strip():
            try:
                import httpx
                resp = httpx.get(url, timeout=10.0, follow_redirects=True, headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                })
                if resp.status_code == 200:
                    raw_html = resp.text
                    # Simple title regex fallback
                    match = re.search(r'<title>(.*?)</title>', raw_html, re.IGNORECASE | re.DOTALL)
                    if match:
                        title = match.group(1).strip()
                    # Strip tags for minimal body fallback
                    text = re.sub(r'<script.*?</script>', '', raw_html, flags=re.DOTALL | re.IGNORECASE)
                    text = re.sub(r'<style.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
                    text = re.sub(r'<.*?>', ' ', text)
                    text = re.sub(r'\s+', ' ', text).strip()
            except Exception as e:
                print(f"Fallback HTTP fetch failed for {url}: {e}")

        if not title:
            title = f"Report from {domain}"

        return {
            "url": url,
            "domain": domain,
            "title": title,
            "text": text[:15000] if text else "",
            "author": author,
            "published_at": date,
            "success": bool(text.strip())
        }
