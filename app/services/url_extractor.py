"""
URL Ingestion and Web Article Extractor for TruthLens.
Extracts title, clean body content, author, publication date, and domain metadata with SSRF protection.
"""

from urllib.parse import urlparse
from typing import Dict, Any, Optional
import ipaddress
import socket
import re

BLOCKED_IP_NETWORKS = [
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("169.254.0.0/16"),  # Link-local / Cloud metadata endpoint
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fc00::/7"),
    ipaddress.ip_network("fe80::/10"),
]

class URLExtractor:
    """Extracts article content and metadata from public web URLs with SSRF safeguards."""

    @staticmethod
    def is_safe_url(url: str) -> bool:
        """Validates that a URL uses HTTP/HTTPS and does not target private IP ranges (SSRF defense)."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in ["http", "https"]:
                return False
            
            hostname = parsed.hostname
            if not hostname:
                return False

            if hostname.lower() in ["localhost", "127.0.0.1", "0.0.0.0", "::1", "metadata.google.internal"]:
                return False

            # Resolve DNS to check against private subnets
            ip_str = socket.gethostbyname(hostname)
            ip_obj = ipaddress.ip_address(ip_str)

            for net in BLOCKED_IP_NETWORKS:
                if ip_obj in net:
                    return False

            return True
        except Exception:
            return False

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
        if not self.is_safe_url(url):
            raise ValueError(f"Invalid or prohibited URL. Access to local/private network addresses is blocked for security.")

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
                    match = re.search(r'<title>(.*?)</title>', raw_html, re.IGNORECASE | re.DOTALL)
                    if match:
                        title = match.group(1).strip()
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
