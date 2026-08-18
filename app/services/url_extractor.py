"""
VERIDIAN Content & Document Extraction Engine.
Extracts clean main-text content from public web articles with hop-by-hop SSRF protection,
and parses local document formats (.txt, .md, .pdf).
"""

import io
import ipaddress
import socket
import urllib.parse
from typing import Dict, Any, Optional
import httpx
import trafilatura

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

class URLExtractor:
    def __init__(self):
        self.blocked_hosts = {
            "localhost",
            "127.0.0.1",
            "0.0.0.0",
            "169.254.169.254",  # AWS/GCP metadata service
            "metadata.google.internal",
            "metadata.azure.com",
        }
        self.timeout = 7.0

    def is_safe_url(self, url: str) -> bool:
        """
        Validates whether a URL resolves to a safe public destination and does not target internal subnets.
        """
        try:
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme not in ["http", "https"]:
                return False

            hostname = parsed.hostname
            if not hostname or hostname.lower() in self.blocked_hosts:
                return False

            # Resolve DNS to IP and check private subnet boundaries
            addr_info = socket.getaddrinfo(hostname, None)
            for item in addr_info:
                ip_str = item[4][0]
                ip = ipaddress.ip_address(ip_str)
                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                    return False

            return True
        except Exception:
            return False

    def extract_article(self, url: str) -> Dict[str, Any]:
        """
        Fetches web page content with hop-by-hop SSRF protection preventing 302 private redirects.
        """
        if not self.is_safe_url(url):
            return {
                "error": "URL failed security validation (Private/Restricted Subnet Target).",
                "text": "",
                "title": ""
            }

        try:
            # Hop-by-hop safe redirect fetcher
            current_url = url
            content = None
            max_redirects = 5

            with httpx.Client(timeout=self.timeout) as client:
                for _ in range(max_redirects):
                    if not self.is_safe_url(current_url):
                        return {"error": "Redirect target failed SSRF security validation.", "text": "", "title": ""}

                    response = client.get(current_url, follow_redirects=False, headers={"User-Agent": "Veridian-Research-Agent/2.0"})
                    if response.is_redirect:
                        current_url = response.headers.get("Location", "")
                        if not current_url:
                            break
                        # Handle relative redirects
                        current_url = urllib.parse.urljoin(url, current_url)
                        continue
                    else:
                        content = response.text
                        break

            if not content:
                content = trafilatura.fetch_url(url)

            if not content:
                return {"error": "Failed to fetch webpage content.", "text": "", "title": ""}

            extracted_text = trafilatura.extract(content, include_comments=False, include_tables=False)
            metadata = trafilatura.extract_metadata(content)

            title = metadata.title if metadata and metadata.title else ""
            author = metadata.author if metadata and metadata.author else ""
            date = metadata.date if metadata and metadata.date else ""

            return {
                "title": title,
                "text": extracted_text or "",
                "author": author,
                "date": date,
                "url": url,
                "domain": urllib.parse.urlparse(url).netloc
            }
        except Exception as e:
            return {"error": f"Extraction error: {str(e)}", "text": "", "title": ""}

    def extract_document_file(self, file_bytes: bytes, filename: str) -> Dict[str, Any]:
        """
        Extracts raw text from uploaded document files (.pdf, .txt, .md).
        """
        filename_lower = filename.lower()

        try:
            # 1. Plain Text / Markdown
            if filename_lower.endswith((".txt", ".md", ".csv")):
                text = file_bytes.decode("utf-8", errors="replace")
                return {"title": filename, "text": text, "format": "text"}

            # 2. PDF Documents
            elif filename_lower.endswith(".pdf"):
                if PdfReader is None:
                    return {"error": "PDF parser (pypdf) is not installed in the environment.", "text": ""}

                pdf_file = io.BytesIO(file_bytes)
                reader = PdfReader(pdf_file)
                extracted_pages = []
                for page in reader.pages[:20]:  # Max 20 pages
                    p_text = page.extract_text()
                    if p_text:
                        extracted_pages.append(p_text.strip())

                full_text = "\n\n".join(extracted_pages)
                return {
                    "title": filename,
                    "text": full_text,
                    "format": "pdf",
                    "pages_count": len(reader.pages)
                }

            else:
                return {"error": f"Unsupported document format: {filename}", "text": ""}
        except Exception as e:
            return {"error": f"Failed to parse document: {str(e)}", "text": ""}
