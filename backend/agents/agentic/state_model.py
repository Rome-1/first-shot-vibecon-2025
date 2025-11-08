"""
State identification and modeling for agentic exploration.
Generates stable StateIDs based on URL, content, and structure.
"""
import hashlib
import io
from typing import Dict, Any, Optional
from urllib.parse import urlparse, parse_qs, urlencode
from playwright.async_api import Page
from PIL import Image
import imagehash


async def main_area_hash(page: Page) -> str:
    """
    Generate perceptual hash of main content area screenshot.
    
    Args:
        page: Playwright page instance
        
    Returns:
        Hex string of perceptual hash (empty string on error)
    """
    try:
        # Try to find main content area
        main_selector = await page.evaluate("""
            () => {
                const selectors = ['[role="main"]', 'main', '#main', '.main-content', 'body'];
                for (const sel of selectors) {
                    const el = document.querySelector(sel);
                    if (el) return sel;
                }
                return 'body';
            }
        """)
        
        # Take screenshot of main area
        element = page.locator(main_selector).first
        screenshot_bytes = await element.screenshot(type="png")
        
        # Compute perceptual hash
        img = Image.open(io.BytesIO(screenshot_bytes))
        phash = imagehash.phash(img)
        return str(phash)
        
    except Exception as e:
        print(f"[StateModel] Error computing main_area_hash: {e}")
        return ""


async def role_histogram(page: Page) -> Dict[str, int]:
    """
    Count ARIA roles and semantic HTML tags on the page.
    
    Args:
        page: Playwright page instance
        
    Returns:
        Dictionary mapping role/tag names to counts
    """
    try:
        histogram = await page.evaluate("""
            () => {
                const counts = {};
                
                // Count ARIA roles
                document.querySelectorAll('[role]').forEach(el => {
                    const role = el.getAttribute('role');
                    counts[`role:${role}`] = (counts[`role:${role}`] || 0) + 1;
                });
                
                // Count semantic tags
                const semanticTags = ['nav', 'header', 'footer', 'main', 'article', 'section', 
                                     'aside', 'button', 'form', 'input', 'select', 'textarea'];
                semanticTags.forEach(tag => {
                    const elements = document.querySelectorAll(tag);
                    if (elements.length > 0) {
                        counts[`tag:${tag}`] = elements.length;
                    }
                });
                
                return counts;
            }
        """)
        return histogram
    except Exception as e:
        print(f"[StateModel] Error computing role_histogram: {e}")
        return {}


async def text_hash(page: Page) -> str:
    """
    Generate stable hash of visible text tokens in main content area.
    
    Args:
        page: Playwright page instance
        
    Returns:
        MD5 hash of normalized text content
    """
    try:
        text_content = await page.evaluate("""
            () => {
                const main = document.querySelector('[role="main"], main, #main, .main-content');
                const target = main || document.body;
                
                // Get visible text
                let text = target.innerText || target.textContent || '';
                
                // Normalize: lowercase, remove extra whitespace, trim
                text = text.toLowerCase()
                          .replace(/\\s+/g, ' ')
                          .trim();
                
                return text;
            }
        """)
        
        return hashlib.md5(text_content.encode('utf-8')).hexdigest()
        
    except Exception as e:
        print(f"[StateModel] Error computing text_hash: {e}")
        return ""


def canonical_url(url: str) -> str:
    """
    Normalize URL for deduplication.
    
    - Lowercase scheme and host
    - Sort query parameters
    - Remove tracking parameters (utm_*, gclid, fbclid)
    - Strip fragments
    
    Args:
        url: Original URL string
        
    Returns:
        Canonical URL string
    """
    try:
        parsed = urlparse(url)
        
        # Lowercase scheme and netloc
        scheme = parsed.scheme.lower()
        netloc = parsed.netloc.lower()
        
        # Parse and filter query params
        params = parse_qs(parsed.query, keep_blank_values=True)
        
        # Remove tracking parameters
        tracking_params = {'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 
                          'utm_content', 'gclid', 'fbclid', 'msclkid', '_ga', 'mc_cid', 'mc_eid'}
        filtered_params = {k: v for k, v in params.items() if k.lower() not in tracking_params}
        
        # Sort params for stability
        sorted_params = sorted(filtered_params.items())
        query = urlencode(sorted_params, doseq=True)
        
        # Rebuild URL without fragment
        canonical = f"{scheme}://{netloc}{parsed.path}"
        if query:
            canonical += f"?{query}"
        
        return canonical
        
    except Exception as e:
        print(f"[StateModel] Error canonicalizing URL: {e}")
        return url


def state_id(url: str, phash: str, txt_hash: str, role_hist: Dict[str, int]) -> str:
    """
    Generate composite StateID from URL, content, and structure.
    
    Args:
        url: Canonical URL
        phash: Perceptual hash of main content screenshot
        txt_hash: Hash of visible text content
        role_hist: Histogram of ARIA roles and semantic tags
        
    Returns:
        Stable StateID string (SHA256 hash)
    """
    try:
        # Sort histogram for stability
        sorted_hist = sorted(role_hist.items())
        hist_str = ",".join(f"{k}:{v}" for k, v in sorted_hist)
        
        # Combine components
        components = f"{url}|{phash}|{txt_hash}|{hist_str}"
        
        # Generate hash
        return hashlib.sha256(components.encode('utf-8')).hexdigest()[:16]
        
    except Exception as e:
        print(f"[StateModel] Error generating state_id: {e}")
        return hashlib.sha256(url.encode('utf-8')).hexdigest()[:16]


async def capture_state(page: Page) -> Dict[str, Any]:
    """
    Capture complete state snapshot of current page.
    
    Args:
        page: Playwright page instance
        
    Returns:
        Dictionary with url, title, phash, text_hash, role_hist, state_id
    """
    try:
        url = page.url
        canonical = canonical_url(url)
        title = await page.title()
        phash = await main_area_hash(page)
        txt_hash = await text_hash(page)
        role_hist = await role_histogram(page)
        sid = state_id(canonical, phash, txt_hash, role_hist)
        
        return {
            "url": url,
            "canonical_url": canonical,
            "title": title,
            "phash": phash,
            "text_hash": txt_hash,
            "role_histogram": role_hist,
            "state_id": sid
        }
        
    except Exception as e:
        print(f"[StateModel] Error capturing state: {e}")
        return {
            "url": page.url,
            "canonical_url": page.url,
            "title": "",
            "phash": "",
            "text_hash": "",
            "role_histogram": {},
            "state_id": hashlib.sha256(page.url.encode()).hexdigest()[:16]
        }
