# =============================================================================
# buyer_search.py — Singing Bowl Outreach CRM
# Searches for potential buyers online using SerpAPI (primary)
# and DuckDuckGo (automatic fallback when SerpAPI key not set / limit hit)
# =============================================================================

import os
import re
import time
import requests
from urllib.parse import urlparse


# =============================================================================
# INTERNAL — SerpAPI Search
# =============================================================================

def _serpapi_search(query: str, api_key: str, num: int = 10) -> list:
    """
    Calls the SerpAPI Google Search endpoint.
    Raises an exception on failure so the caller can fall back.
    """
    params = {
        "engine":  "google",
        "q":       query,
        "api_key": api_key,
        "num":     num,
        "hl":      "en",
        "gl":      "us",
    }
    resp = requests.get(
        "https://serpapi.com/search.json",
        params=params,
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()

    if "error" in data:
        raise ValueError(f"SerpAPI error: {data['error']}")

    results = []
    for item in data.get("organic_results", []):
        link   = item.get("link", "")
        domain = _clean_domain(link)
        results.append({
            "title":    item.get("title", "Unknown"),
            "link":     link,
            "snippet":  item.get("snippet", ""),
            "domain":   domain,
            "platform": _detect_platform(link),
            "source":   "Google (SerpAPI)",
        })
    return results


# =============================================================================
# INTERNAL — DuckDuckGo Fallback
# =============================================================================

def _ddg_search(query: str, num: int = 10) -> list:
    """
    Uses the duckduckgo_search library as a free fallback.
    Returns an empty list if the library isn't installed or DDG fails.
    """
    try:
        from duckduckgo_search import DDGS
        results = []
        with DDGS(timeout=20) as ddgs:
            for r in ddgs.text(query, max_results=num):
                link   = r.get("href", "")
                domain = _clean_domain(link)
                results.append({
                    "title":    r.get("title",  "Unknown"),
                    "link":     link,
                    "snippet":  r.get("body",   ""),
                    "domain":   domain,
                    "platform": _detect_platform(link),
                    "source":   "DuckDuckGo",
                })
        return results
    except ImportError:
        print("[SEARCH] duckduckgo_search not installed. Run: pip install duckduckgo-search")
        return []
    except Exception as e:
        print(f"[SEARCH] DuckDuckGo error: {e}")
        return []


# =============================================================================
# INTERNAL — Helpers
# =============================================================================

def _clean_domain(url: str) -> str:
    """Strips www. and returns bare domain."""
    try:
        return urlparse(url).netloc.replace("www.", "")
    except Exception:
        return url


def _detect_platform(link: str) -> str:
    """Guesses the selling platform from the URL."""
    ll = (link or "").lower()
    if "etsy.com"      in ll: return "Etsy"
    if "amazon.com"    in ll: return "Amazon"
    if "shopify.com"   in ll: return "Shopify"
    if "instagram.com" in ll: return "Instagram"
    if "facebook.com"  in ll: return "Facebook"
    if "linkedin.com"  in ll: return "LinkedIn"
    if "twitter.com"   in ll: return "Website"
    if "x.com"         in ll: return "Website"
    return "Website"


def _build_query(raw_query: str) -> str:
    """
    Enhances a raw user query to find buyer/retailer leads.
    e.g. "singing bowls" → "singing bowls retailers wholesale buyers contact"
    """
    raw = raw_query.strip()
    # Don't double-add keywords if they're already present
    if any(kw in raw.lower() for kw in ["buyer", "retailer", "store", "shop", "wholesale"]):
        return raw
    return f"{raw} retailers stores wholesale buyers contact"


# =============================================================================
# PUBLIC — Search Buyers Online
# =============================================================================

def search_buyers(query: str, api_key: str = None, num: int = 10) -> dict:
    """
    Search for potential buyers online.
    Primary:  SerpAPI (if api_key provided)
    Fallback: DuckDuckGo (free, no key needed)

    Returns:
        {
            "results":    [ { title, link, snippet, domain, platform, source } ],
            "source":     "Google (SerpAPI)" | "DuckDuckGo" | None,
            "error":      None | "error message string",
            "query_used": "the enhanced query that was sent",
        }
    """
    enhanced = _build_query(query)

    # ── Try SerpAPI ──────────────────────────────────────────────────────────
    if api_key and api_key.strip():
        try:
            raw = _serpapi_search(enhanced, api_key.strip(), num)
            if raw:
                return {
                    "results":    raw,
                    "source":     "Google (SerpAPI)",
                    "error":      None,
                    "query_used": enhanced,
                }
            # Empty results — fall through to DDG
        except Exception as e:
            print(f"[SEARCH] SerpAPI failed ({e}), falling back to DuckDuckGo …")

    # ── Fallback: DuckDuckGo ─────────────────────────────────────────────────
    raw = _ddg_search(enhanced, num)
    if raw:
        return {
            "results":    raw,
            "source":     "DuckDuckGo",
            "error":      None,
            "query_used": enhanced,
        }

    return {
        "results":    [],
        "source":     None,
        "error":      "No results found. Check your internet connection or try a different query.",
        "query_used": enhanced,
    }


# =============================================================================
# PUBLIC — Lookup a Specific Buyer by Name
# =============================================================================

def lookup_buyer(name: str, api_key: str = None) -> dict:
    """
    Look up a specific company/buyer by name.
    Finds their website, description, and social media links.

    Returns:
        {
            "company":      str,
            "website":      str,
            "domain":       str,
            "description":  str,
            "platform":     str,
            "social_links": { instagram, facebook, linkedin, etsy, … },
            "source":       str,
            "error":        None | str,
        }
    """
    if not name or not name.strip():
        return {"error": "Company name is required.", "company": ""}

    query  = f'"{name.strip()}" official website contact about'
    result = search_buyers(query, api_key, num=8)

    if result["error"] or not result["results"]:
        return {
            "error":   result.get("error") or "No results found.",
            "company": name,
        }

    results = result["results"]
    primary = results[0]

    # Collect social / marketplace links from all results
    social = {}
    social_map = {
        "instagram.com": "instagram",
        "facebook.com":  "facebook",
        "linkedin.com":  "linkedin",
        "twitter.com":   "twitter",
        "x.com":         "twitter",
        "etsy.com":      "etsy",
        "amazon.com":    "amazon",
    }
    for r in results:
        link = r.get("link", "")
        ll   = link.lower()
        for host, key in social_map.items():
            if host in ll and key not in social:
                social[key] = link

    return {
        "company":      name,
        "website":      primary["link"],
        "domain":       primary["domain"],
        "description":  primary["snippet"],
        "platform":     primary["platform"],
        "social_links": social,
        "source":       result["source"],
        "error":        None,
    }
