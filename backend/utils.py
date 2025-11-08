import re
import ipaddress
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from typing import Optional


class URLValidator:
    """Validates URLs and prevents SSRF attacks"""

    RESERVED_RANGES = [
        ipaddress.ip_network("127.0.0.0/8"),
        ipaddress.ip_network("10.0.0.0/8"),
        ipaddress.ip_network("172.16.0.0/12"),
        ipaddress.ip_network("192.168.0.0/16"),
        ipaddress.ip_network("169.254.0.0/16"),
        ipaddress.ip_network("::1/128"),
        ipaddress.ip_network("fc00::/7"),
    ]

    @staticmethod
    def validate_url(url: str) -> tuple[bool, Optional[str]]:
        """Validate URL and check for SSRF
        
        Returns:
            (is_valid, error_message)
        """
        try:
            parsed = urlparse(url)
            
            # Check scheme
            if parsed.scheme not in ["http", "https"]:
                return False, "Only http and https schemes are allowed"
            
            # Check hostname
            if not parsed.hostname:
                return False, "Invalid hostname"
            
            # Try to resolve to IP and check if it's in reserved ranges
            try:
                ip = ipaddress.ip_address(parsed.hostname)
                for reserved_range in URLValidator.RESERVED_RANGES:
                    if ip in reserved_range:
                        return False, f"Access to internal/reserved IP {ip} is not allowed"
            except ValueError:
                # Not an IP address, it's a hostname - that's fine
                pass
            
            return True, None
        except Exception as e:
            return False, f"Invalid URL: {str(e)}"


class URLNormalizer:
    """Normalizes URLs for deduplication"""

    TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "fbclid"}

    @staticmethod
    def normalize(url: str, remove_tracking: bool = True) -> str:
        """Normalize URL for deduplication
        
        - Lowercase hostname
        - Remove fragment
        - Sort query parameters
        - Optionally remove tracking parameters
        """
        parsed = urlparse(url)
        
        # Lowercase hostname
        hostname = parsed.hostname.lower() if parsed.hostname else ""
        netloc = hostname
        if parsed.port:
            netloc = f"{hostname}:{parsed.port}"
        
        # Parse and sort query params
        query_params = parse_qs(parsed.query, keep_blank_values=True)
        if remove_tracking:
            query_params = {k: v for k, v in query_params.items() if k not in URLNormalizer.TRACKING_PARAMS}
        
        sorted_query = urlencode(sorted(query_params.items()), doseq=True)
        
        # Rebuild URL without fragment
        normalized = urlunparse((
            parsed.scheme,
            netloc,
            parsed.path or "/",
            parsed.params,
            sorted_query,
            ""  # No fragment
        ))
        
        return normalized

    @staticmethod
    def is_same_origin(base_url: str, target_url: str) -> bool:
        """Check if two URLs have the same origin"""
        base_parsed = urlparse(base_url)
        target_parsed = urlparse(target_url)
        
        return (
            base_parsed.scheme == target_parsed.scheme and
            base_parsed.hostname == target_parsed.hostname and
            base_parsed.port == target_parsed.port
        )


class ActionSafetyChecker:
    """Checks if an action is safe to perform"""

    DESTRUCTIVE_KEYWORDS = [
        "logout", "log-out", "signout", "sign-out",
        "delete", "remove", "cancel",
        "purchase", "buy", "checkout", "pay", "payment",
        "confirm order", "place order", "submit order"
    ]

    @staticmethod
    def is_safe_action(text: str) -> bool:
        """Check if action text contains destructive keywords"""
        text_lower = text.lower()
        return not any(keyword in text_lower for keyword in ActionSafetyChecker.DESTRUCTIVE_KEYWORDS)


def slugify(text: str) -> str:
    """Convert text to URL-safe slug"""
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '-', text)
    text = text.strip('-')
    return text[:50]  # Limit length
