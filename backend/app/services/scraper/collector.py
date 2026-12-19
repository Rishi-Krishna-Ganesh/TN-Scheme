"""
Compliant Multi-Channel Government Data Collection Pipeline.

Supported Channels:
1. Official Open Government Data APIs (e.g., data.gov.in OGD REST catalog & structured CSV/JSON uploads)
2. Permitted HTML scraping (Python Requests + BeautifulSoup4) strictly honoring robots.txt
3. Official PDF Government Order (G.O.) & Gazette text extraction (pypdf)
4. Scanned document OCR extraction (pytesseract + Pillow, with clean fallback when Tesseract binary is absent)
5. Manual Administrator structured JSON / CSV / G.O. document uploads

ETHICAL & SECURITY COMPLIANCE:
- Never bypasses CAPTCHA, anti-bot gates, authentication walls, HTTP 401/403, or robots.txt disallow rules.
- Immediately halts automated fetch and marks source for manual administrator upload if gated.
"""
from __future__ import annotations

import csv
import io
import json
import re
from typing import Any, Dict, List
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

from app.core.config import settings

TRANSPARENT_USER_AGENT = (
    "TNRuralSchemeRecommenderAcademicBot/1.0 (+Informational-Prototype; Respects-Robots-Txt)"
)
CAPTCHA_INDICATORS = (
    "captcha",
    "g-recaptcha",
    "h-captcha",
    "cf-turnstile",
    "verify you are human",
    "access denied",
)


def is_allowed_by_robots(target_url: str, timeout: float = 4.0) -> bool:
    """Checks site robots.txt; defaults conservatively if explicitly disallowed."""
    try:
        parsed = urlparse(target_url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        resp = requests.get(
            robots_url,
            headers={"User-Agent": TRANSPARENT_USER_AGENT},
            timeout=timeout,
        )
        if resp.status_code == 200:
            rp = RobotFileParser()
            rp.parse(resp.text.splitlines())
            return rp.can_fetch(TRANSPARENT_USER_AGENT, target_url)
        return True
    except Exception:
        return True


def fetch_permitted_government_page(url: str, timeout: float = 6.0) -> Dict[str, Any]:
    """
    Fetches a public government scheme page politely while enforcing robots.txt
    and refusing to interact with CAPTCHA or restricted endpoints.
    """
    if not is_allowed_by_robots(url, timeout=3.5):
        return {
            "url": url,
            "ok": False,
            "status": "DISALLOWED_BY_ROBOTS_TXT",
            "http_status": None,
            "extracted_items": [],
            "message": "Automated crawl skipped per robots.txt policy. Use manual G.O. upload.",
        }

    try:
        resp = requests.get(
            url,
            headers={"User-Agent": TRANSPARENT_USER_AGENT, "Accept": "text/html,application/xhtml+xml"},
            timeout=timeout,
        )
        if resp.status_code in (401, 403, 429):
            return {
                "url": url,
                "ok": False,
                "status": "RESTRICTED_OR_RATE_LIMITED",
                "http_status": resp.status_code,
                "extracted_items": [],
                "message": f"HTTP {resp.status_code}: Access restricted. Halting without bypass; manual admin review required.",
            }

        lower_snippet = resp.text[:5000].lower()
        if any(marker in lower_snippet for marker in CAPTCHA_INDICATORS):
            return {
                "url": url,
                "ok": False,
                "status": "CAPTCHA_GATED_MANUAL_REQUIRED",
                "http_status": resp.status_code,
                "extracted_items": [],
                "message": "Bot/CAPTCHA gate detected. Automated collection halted per compliance rules.",
            }

        soup = BeautifulSoup(resp.text, "html.parser")
        page_title = (soup.title.string.strip() if soup.title and soup.title.string else url)
        extracted_links: List[Dict[str, str]] = []

        for anchor in soup.find_all("a", href=True):
            txt = " ".join(anchor.get_text(" ", strip=True).split())
            href = anchor["href"]
            if len(txt) >= 10 and any(
                kw in txt.lower()
                for kw in ("scheme", "yojana", "thittam", "scholarship", "pension", "subsidy", "திட்டம்", "உதவி")
            ):
                extracted_links.append({"title": txt[:200], "href": href[:300]})
            if len(extracted_links) >= 15:
                break

        return {
            "url": url,
            "ok": resp.status_code == 200,
            "status": "FETCHED_OK" if resp.status_code == 200 else f"HTTP_{resp.status_code}",
            "http_status": resp.status_code,
            "page_title": page_title,
            "extracted_items": extracted_links,
            "message": f"Extracted {len(extracted_links)} candidate scheme references.",
        }
    except requests.RequestException as exc:
        return {
            "url": url,
            "ok": False,
            "status": "NETWORK_UNREACHABLE_OR_TIMEOUT",
            "http_status": None,
            "extracted_items": [],
            "message": f"Network/SSL check note: {str(exc)[:180]}",
        }


def fetch_data_gov_in_records(resource_id: str, limit: int = 10) -> Dict[str, Any]:
    """Queries official data.gov.in OGD API when an API key is configured."""
    if not settings.DATA_GOV_IN_API_KEY:
        return {
            "ok": False,
            "status": "API_KEY_NOT_CONFIGURED",
            "records": [],
            "message": "Set DATA_GOV_IN_API_KEY in .env to enable live data.gov.in API sync, or upload OGD CSV/JSON directly.",
        }
    api_url = f"https://api.data.gov.in/resource/{resource_id}"
    try:
        resp = requests.get(
            api_url,
            params={"api-key": settings.DATA_GOV_IN_API_KEY, "format": "json", "limit": limit},
            headers={"User-Agent": TRANSPARENT_USER_AGENT},
            timeout=6.0,
        )
        resp.raise_for_status()
        payload = resp.json()
        return {
            "ok": True,
            "status": "OGD_SYNC_OK",
            "records": payload.get("records", []),
            "message": f"Retrieved {len(payload.get('records', []))} records from data.gov.in.",
        }
    except Exception as exc:
        return {"ok": False, "status": "OGD_API_ERROR", "records": [], "message": str(exc)[:200]}


def extract_text_from_pdf_bytes(file_bytes: bytes) -> Dict[str, Any]:
    """Extracts text and structured metadata (G.O. numbers, Rupee amounts, income ceilings) from official PDFs."""
    reader = PdfReader(io.BytesIO(file_bytes))
    pages_text = []
    for page in reader.pages:
        pages_text.append(page.extract_text() or "")
    full_text = "\n".join(pages_text).strip()
    return parse_government_order_text(full_text, page_count=len(reader.pages))


def extract_text_via_ocr_bytes(image_bytes: bytes) -> Dict[str, Any]:
    """Runs Tamil + English OCR on scanned Government Orders using Pillow + pytesseract."""
    try:
        from PIL import Image
        import pytesseract

        img = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(img, lang="tam+eng")
        parsed = parse_government_order_text(text, page_count=1)
        parsed["extraction_mode"] = "OCR (tam+eng)"
        return parsed
    except Exception as exc:
        return {
            "ok": False,
            "extraction_mode": "OCR_UNAVAILABLE",
            "raw_text": "",
            "detected_go_references": [],
            "detected_amounts_inr": [],
            "message": (
                f"Tesseract OCR binary not detected in Windows PATH ({str(exc)[:120]}). "
                "Upload searchable PDF/CSV/JSON or install Tesseract-OCR with 'tam' language pack."
            ),
        }


def parse_government_order_text(text: str, page_count: int = 1) -> Dict[str, Any]:
    """Extracts Government Order references and rupee figures from G.O. / Gazette text."""
    go_matches = re.findall(r"G\.?O\.?\s*\(?[A-Za-z0-9.]+\)?\s*No\.?\s*\d+", text, flags=re.IGNORECASE)
    rupee_matches = re.findall(r"(?:Rs\.?|INR|₹)\s*([\d,]+)", text, flags=re.IGNORECASE)
    amounts = []
    for r in rupee_matches:
        try:
            amounts.append(float(r.replace(",", "")))
        except ValueError:
            pass
    return {
        "ok": True,
        "extraction_mode": "PDF_TEXT_PARSER",
        "page_count": page_count,
        "raw_text": text[:4000],
        "detected_go_references": list(dict.fromkeys(go_matches))[:10],
        "detected_amounts_inr": sorted(set(amounts), reverse=True)[:10],
    }


def parse_structured_dataset_upload(filename: str, content_bytes: bytes) -> List[Dict[str, Any]]:
    """Parses Administrator uploaded JSON or CSV structured government scheme files."""
    text = content_bytes.decode("utf-8-sig")
    if filename.lower().endswith(".json"):
        data = json.loads(text)
        return data if isinstance(data, list) else [data]
    if filename.lower().endswith(".csv"):
        reader = csv.DictReader(io.StringIO(text))
        records = []
        for row in reader:
            cleaned = dict(row)
            if "subsidy_amount_inr" in cleaned and cleaned["subsidy_amount_inr"]:
                try:
                    cleaned["subsidy_amount_inr"] = float(str(cleaned["subsidy_amount_inr"]).replace(",", ""))
                except ValueError:
                    cleaned["subsidy_amount_inr"] = 0.0
            if "eligibility_rules" in cleaned and isinstance(cleaned["eligibility_rules"], str):
                try:
                    cleaned["eligibility_rules"] = json.loads(cleaned["eligibility_rules"])
                except Exception:
                    cleaned["eligibility_rules"] = {}
            if "required_documents" in cleaned and isinstance(cleaned["required_documents"], str):
                cleaned["required_documents"] = [
                    d.strip() for d in cleaned["required_documents"].split("|") if d.strip()
                ]
            records.append(cleaned)
        return records
    raise ValueError("Unsupported dataset format. Upload .json or .csv structured dataset.")
