"""
URL Feature Extraction Module for Phishing Detection
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

This module extracts purely lexical, structural, and syntactic features directly
from raw URL strings without making network calls, visiting websites, or downloading content.
"""
from typing import Dict, List, Any, Optional
import urllib.parse
import re
import ipaddress
import tldextract


# Pre-compiled regular expressions for performance and safety
IP_CANDIDATE_REGEX = re.compile(r"^\[?([a-fA-F0-9:.]+)\]?(?::\d+)?$")
PERCENT_ENCODING_REGEX = re.compile(r"%[0-9a-fA-F]{2}")
SPECIAL_CHARS = set("@?=&%_+~#!$*,")

# Target high-risk keywords commonly used in impersonation scams and phishing
SUSPICIOUS_KEYWORDS = (
    "login", "signin", "verify", "verification", "account", "banking",
    "secure", "security", "govpay", "fine", "police", "traffic", "portal",
    "update", "wallet", "authenticate", "confirm", "passcode", "identity"
)


class URLFeatureExtractor:
    """
    Offline URL Feature Extractor for Phishing Detection.

    Extracts 18 numeric features directly from URL strings.
    Guaranteed to make ZERO network calls.
    """

    FEATURE_NAMES = [
        "url_length",
        "hostname_length",
        "path_length",
        "query_length",
        "num_dots",
        "num_hyphens",
        "num_digits",
        "num_subdomains",
        "num_special_chars",
        "digit_ratio",
        "is_ip_address",
        "has_https",
        "has_explicit_port",
        "has_user_info",
        "num_query_params",
        "has_url_encoding",
        "has_punycode",
        "suspicious_keyword_count",
    ]

    FEATURE_DOCUMENTATION: Dict[str, Dict[str, str]] = {
        "url_length": {
            "definition": "Total character count of the URL string.",
            "calculation": "len(url)",
            "purpose": "Phishing URLs often embed obfuscated paths, subdomains, or credentials to evade detection.",
            "limitations": "Legitimate enterprise URLs with search queries, CDN tokens, or SSO can also be very long.",
        },
        "hostname_length": {
            "definition": "Character count of the hostname (netloc without port or authentication).",
            "calculation": "len(parsed_hostname)",
            "purpose": "Attackers often use excessively long hostnames or nested subdomains to impersonate legitimate services.",
            "limitations": "Some legitimate internationalized or regional government domains are naturally lengthy.",
        },
        "path_length": {
            "definition": "Length of the path component in the URL.",
            "calculation": "len(parsed.path)",
            "purpose": "Deeply nested directory structures are frequently used to hide malicious phishing landing pages.",
            "limitations": "RESTful web APIs and CMS platforms often generate long semantic paths legitimately.",
        },
        "query_length": {
            "definition": "Length of the query string following '?' in the URL.",
            "calculation": "len(parsed.query)",
            "purpose": "Phishing kits often pass victim tracking tokens or base64 payloads inside query parameters.",
            "limitations": "Legitimate analytics, search engines, and referral links frequently have lengthy query strings.",
        },
        "num_dots": {
            "definition": "Total number of dot (.) characters in the entire URL.",
            "calculation": "url.count('.')",
            "purpose": "Multiple dots often indicate excessive subdomains (e.g. govpay.traffic-fines.police.fake.com).",
            "limitations": "Legitimate sites hosting file downloads (.html, .tar.gz) or multi-level domains have multiple dots.",
        },
        "num_hyphens": {
            "definition": "Total number of hyphen (-) characters in the entire URL.",
            "calculation": "url.count('-')",
            "purpose": "Hyphens are frequently used in typosquatting and deceptive brand names (e.g. srilanka-gov-police).",
            "limitations": "Many legitimate websites use kebab-case in article slugs and hyphenated company names.",
        },
        "num_digits": {
            "definition": "Total count of numeric digit characters (0-9) in the URL.",
            "calculation": "sum(c.isdigit() for c in url)",
            "purpose": "High digit counts appear in randomly generated domain names (DGA) and session tracking phishing URLs.",
            "limitations": "Product IDs, dates, and order confirmation URLs legitimately include numeric characters.",
        },
        "num_subdomains": {
            "definition": "Number of subdomain components preceding the registered domain.",
            "calculation": "len(subdomain.split('.')) if subdomain else 0",
            "purpose": "Attackers frequently create deceptive subdomains resembling official services on free hosting platforms.",
            "limitations": "Complex corporate networks and CDNs (e.g. us-east-1.cdn.aws...) use multiple subdomains legitimately.",
        },
        "num_special_chars": {
            "definition": "Count of special characters (@, ?, =, &, %, _, +, ~, #, !, $, *, ,) in the URL.",
            "calculation": "Count of characters belonging to the target special character set.",
            "purpose": "Attackers use special characters to obfuscate targets, pass tokens, or redirect victims.",
            "limitations": "Complex API queries and dynamic web applications naturally contain query delimiters (&, =).",
        },
        "digit_ratio": {
            "definition": "Ratio of numeric digits to the total length of the URL.",
            "calculation": "num_digits / url_length (0.0 if length is 0)",
            "purpose": "Measures numeric density; high ratios frequently correlate with machine-generated phishing links.",
            "limitations": "Short URLs containing numeric IDs can have high digit ratios without being malicious.",
        },
        "is_ip_address": {
            "definition": "Binary indicator (1 or 0) of whether the hostname is an IPv4 or IPv6 address.",
            "calculation": "ipaddress.ip_address() validation on hostname.",
            "purpose": "Legitimate government services use official domain names; raw IP addresses in links are high-risk.",
            "limitations": "Local network devices (routers, IoT) legitimately use IP addresses.",
        },
        "has_https": {
            "definition": "Binary indicator (1 or 0) of whether the scheme is HTTPS.",
            "calculation": "1 if scheme.lower() == 'https' else 0",
            "purpose": "Captures the encryption protocol used by the URL.",
            "limitations": "Modern phishing sites overwhelmingly use free TLS/HTTPS certificates; HTTPS does NOT mean safe.",
        },
        "has_explicit_port": {
            "definition": "Binary indicator (1 or 0) of whether a non-standard port is explicitly specified.",
            "calculation": "1 if parsed.port and parsed.port not in (80, 443) else 0",
            "purpose": "Attackers sometimes host phishing servers on non-standard ports (e.g. :8080, :8443) to evade filters.",
            "limitations": "Development, testing, and internal enterprise dashboards frequently use explicit ports.",
        },
        "has_user_info": {
            "definition": "Binary indicator (1 or 0) of whether username/password credentials exist in the URL.",
            "calculation": "1 if parsed.username or parsed.password else 0",
            "purpose": "The @ symbol in URLs was historically used to trick users (e.g. http://google.com@evil.com).",
            "limitations": "Some internal FTP or basic authentication web hooks legitimately use userinfo.",
        },
        "num_query_params": {
            "definition": "Number of key-value parameters present in the URL query string.",
            "calculation": "len(urllib.parse.parse_qsl(query, keep_blank_values=True))",
            "purpose": "Phishing kits often use complex query structures to pass victim email addresses or redirect tokens.",
            "limitations": "E-commerce filters, tracking links, and search engines legitimately use numerous query parameters.",
        },
        "has_url_encoding": {
            "definition": "Binary indicator (1 or 0) of percent-encoded characters (%XX) in the URL.",
            "calculation": "1 if re.search(r'%[0-9a-fA-F]{2}', url) else 0",
            "purpose": "Attackers encode sensitive characters or Cyrillic homoglyphs to bypass rudimentary keyword filters.",
            "limitations": "Standard URLs legitimately encode spaces (%20) and non-ASCII path characters.",
        },
        "has_punycode": {
            "definition": "Binary indicator (1 or 0) of whether the hostname uses Punycode encoding (xn--).",
            "calculation": "1 if 'xn--' in hostname.lower() else 0",
            "purpose": "Punycode is frequently used in IDN homograph attacks to impersonate Latin brand characters.",
            "limitations": "Legitimate non-Latin script websites (e.g. Sinhala/Tamil local language domains) use Punycode validly.",
        },
        "suspicious_keyword_count": {
            "definition": "Count of occurrences of common impersonation and scam terms in the URL.",
            "calculation": "Count of matched keywords (e.g. verify, login, govpay, fine, police, portal, update).",
            "purpose": "Detects semantic lures common in Sri Lankan government impersonation phishing campaigns.",
            "limitations": "Legitimate login pages and government portals also contain these keywords naturally.",
        },
    }

    def __init__(self):
        """
        Initialize the offline URL Feature Extractor.
        Configures tldextract strictly offline with suffix_list_urls=None to prevent any network calls.
        """
        # suffix_list_urls=None forces tldextract to use its built-in offline snapshot without fetching from the web
        self._tld_extractor = tldextract.TLDExtract(cache_dir=False, suffix_list_urls=None)

    def extract_features(self, url: Optional[str]) -> Dict[str, float]:
        """
        Extract numeric features from a URL string.

        Args:
            url: The input URL string to inspect.

        Returns:
            A dictionary mapping feature names to numeric values (float or int).
        """
        # Handle empty, None, or non-string inputs safely
        if not url or not isinstance(url, str):
            return {name: 0.0 for name in self.FEATURE_NAMES}

        url_str = url.strip()
        if not url_str:
            return {name: 0.0 for name in self.FEATURE_NAMES}

        # Normalize URL for parsing if scheme is missing
        # urlsplit requires a scheme to identify netloc correctly
        has_scheme = "://" in url_str
        if not has_scheme:
            # Check for scheme-relative URL or plain domain
            if url_str.startswith("//"):
                parse_url = "http:" + url_str
            else:
                parse_url = "http://" + url_str
        else:
            parse_url = url_str

        try:
            parsed = urllib.parse.urlsplit(parse_url)
        except Exception:
            # In case of malformed URLs that crash urlsplit
            return self._extract_fallback(url_str)

        scheme = parsed.scheme.lower() if has_scheme else ""
        netloc = parsed.netloc or ""
        path = parsed.path or ""
        query = parsed.query or ""

        # Extract hostname (stripping port and userinfo)
        hostname = parsed.hostname or ""
        if not hostname and netloc:
            # Fallback for hostnames urlsplit couldn't parse directly
            clean_netloc = netloc.split("@")[-1].split(":")[0]
            hostname = clean_netloc.strip("[]")

        # 1. Length features
        url_length = float(len(url_str))
        hostname_length = float(len(hostname))
        path_length = float(len(path))
        query_length = float(len(query))

        # 2. Character counts
        num_dots = float(url_str.count("."))
        num_hyphens = float(url_str.count("-"))
        num_digits = float(sum(c.isdigit() for c in url_str))
        num_special_chars = float(sum(c in SPECIAL_CHARS for c in url_str))

        # 3. Digit ratio
        digit_ratio = (num_digits / url_length) if url_length > 0 else 0.0

        # 4. Offline subdomain extraction using tldextract
        num_subdomains = 0.0
        if hostname:
            try:
                ext = self._tld_extractor(hostname)
                if ext.subdomain:
                    num_subdomains = float(len(ext.subdomain.split(".")))
            except Exception:
                num_subdomains = 0.0

        # 5. IP-address hostname check
        is_ip = 0.0
        if hostname:
            clean_host = hostname.strip("[]")
            try:
                ipaddress.ip_address(clean_host)
                is_ip = 1.0
            except ValueError:
                is_ip = 0.0

        # 6. HTTPS presence
        has_https = 1.0 if scheme == "https" else 0.0

        # 7. Explicit port presence
        has_explicit_port = 0.0
        try:
            if parsed.port is not None and parsed.port not in (80, 443):
                has_explicit_port = 1.0
        except ValueError:
            # In case port is non-numeric/invalid
            has_explicit_port = 1.0

        # 8. User information in URL (user:pass@host)
        has_user_info = 1.0 if (parsed.username or parsed.password) else 0.0

        # 9. Query parameter count
        num_query_params = 0.0
        if query:
            try:
                params = urllib.parse.parse_qsl(query, keep_blank_values=True)
                num_query_params = float(len(params))
            except Exception:
                num_query_params = float(query.count("&") + 1)

        # 10. URL encoding presence
        has_url_encoding = 1.0 if bool(PERCENT_ENCODING_REGEX.search(url_str)) else 0.0

        # 11. Punycode presence
        has_punycode = 1.0 if "xn--" in hostname.lower() else 0.0

        # 12. Suspicious keyword count
        url_lower = url_str.lower()
        suspicious_count = float(sum(keyword in url_lower for keyword in SUSPICIOUS_KEYWORDS))

        return {
            "url_length": url_length,
            "hostname_length": hostname_length,
            "path_length": path_length,
            "query_length": query_length,
            "num_dots": num_dots,
            "num_hyphens": num_hyphens,
            "num_digits": num_digits,
            "num_subdomains": num_subdomains,
            "num_special_chars": num_special_chars,
            "digit_ratio": round(digit_ratio, 6),
            "is_ip_address": is_ip,
            "has_https": has_https,
            "has_explicit_port": has_explicit_port,
            "has_user_info": has_user_info,
            "num_query_params": num_query_params,
            "has_url_encoding": has_url_encoding,
            "has_punycode": has_punycode,
            "suspicious_keyword_count": suspicious_count,
        }

    def extract_domain_group(self, url: Optional[str]) -> str:
        """
        Extract the registered domain (e.g. 'example.com') from a URL.
        Used strictly as a group identifier for GroupKFold train/val/test splitting
        to prevent target leakage across dataset partitions.

        NEVER to be used as a model input feature.
        """
        if not url or not isinstance(url, str):
            return "unknown_domain"

        url_str = url.strip()
        if "://" not in url_str:
            url_str = "http://" + url_str

        try:
            parsed = urllib.parse.urlsplit(url_str)
            hostname = parsed.hostname or parsed.netloc.split("@")[-1].split(":")[0]
            clean_host = hostname.strip("[]").lower()
            
            # Check if hostname is an IP address
            try:
                ipaddress.ip_address(clean_host)
                return f"ip_{clean_host}"
            except ValueError:
                pass

            ext = self._tld_extractor(clean_host)
            if ext.domain and ext.suffix:
                return f"{ext.domain}.{ext.suffix}".lower()
            elif ext.domain:
                return ext.domain.lower()
            return clean_host or "unknown_domain"
        except Exception:
            return "unknown_domain"

    def _extract_fallback(self, url_str: str) -> Dict[str, float]:
        """Fallback extraction for severely malformed URLs."""
        url_length = float(len(url_str))
        num_digits = float(sum(c.isdigit() for c in url_str))
        digit_ratio = (num_digits / url_length) if url_length > 0 else 0.0

        features = {name: 0.0 for name in self.FEATURE_NAMES}
        features["url_length"] = url_length
        features["num_dots"] = float(url_str.count("."))
        features["num_hyphens"] = float(url_str.count("-"))
        features["num_digits"] = num_digits
        features["num_special_chars"] = float(sum(c in SPECIAL_CHARS for c in url_str))
        features["digit_ratio"] = round(digit_ratio, 6)
        features["has_url_encoding"] = 1.0 if bool(PERCENT_ENCODING_REGEX.search(url_str)) else 0.0
        url_lower = url_str.lower()
        features["suspicious_keyword_count"] = float(sum(k in url_lower for k in SUSPICIOUS_KEYWORDS))
        return features
