"""
Unit Tests for URL Feature Extraction Module
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Comprehensive tests for all 18 lexical and structural URL features.
Uses strictly safe fictional URLs and RFC 2606 reserved example domains.
Verifies zero network requests are made.
"""
import pytest
import socket
from unittest.mock import patch
from machine_learning.src.feature_extractor import URLFeatureExtractor


@pytest.fixture
def extractor():
    """Provides a shared URLFeatureExtractor instance."""
    return URLFeatureExtractor()


# 1. Normal HTTPS URL Test
def test_normal_https_url(extractor):
    url = "https://www.example.com/services/portal"
    features = extractor.extract_features(url)
    assert features["has_https"] == 1.0
    assert features["has_explicit_port"] == 0.0
    assert features["is_ip_address"] == 0.0
    assert features["num_subdomains"] == 1.0  # 'www'
    assert features["hostname_length"] == len("www.example.com")
    assert features["path_length"] == len("/services/portal")
    assert features["query_length"] == 0.0
    assert features["has_punycode"] == 0.0


# 2. HTTP URL Test
def test_http_url(extractor):
    url = "http://example.org/about-us"
    features = extractor.extract_features(url)
    assert features["has_https"] == 0.0
    assert features["num_hyphens"] >= 1.0
    assert features["num_subdomains"] == 0.0


# 3. Subdomains Test
def test_nested_subdomains(extractor):
    url = "https://portal.traffic.fines.example.com/pay"
    features = extractor.extract_features(url)
    # Subdomain is 'portal.traffic.fines' -> 3 subdomains
    assert features["num_subdomains"] == 3.0
    assert features["num_dots"] >= 4.0


# 4. IP-Address Hostnames (IPv4 & IPv6)
def test_ipv4_address_hostname(extractor):
    # RFC 5737 TEST-NET-1 documentation IP (safe fictional)
    url = "http://192.0.2.1/login"
    features = extractor.extract_features(url)
    assert features["is_ip_address"] == 1.0
    assert features["num_digits"] == 6.0  # 1, 9, 2, 0, 2, 1
    assert features["suspicious_keyword_count"] >= 1.0  # 'login'


def test_ipv6_address_hostname(extractor):
    # RFC 3849 Documentation IPv6 prefix (safe fictional)
    url = "http://[2001:db8::1]:8080/secure/auth"
    features = extractor.extract_features(url)
    assert features["is_ip_address"] == 1.0
    assert features["has_explicit_port"] == 1.0
    assert features["suspicious_keyword_count"] >= 1.0  # 'secure'


# 5. Lookalike / Punycode Hostnames
def test_punycode_hostname(extractor):
    # 'xn--' indicates an Internationalized Domain Name (IDN homograph candidate)
    url = "http://xn--gogl-0ra.example.com/signin"
    features = extractor.extract_features(url)
    assert features["has_punycode"] == 1.0
    assert features["suspicious_keyword_count"] >= 1.0  # 'signin'


# 6. Long URLs
def test_long_url_with_nested_path(extractor):
    long_path = "/".join(["segment" + str(i) for i in range(25)])
    url = f"https://example.com/{long_path}"
    features = extractor.extract_features(url)
    assert features["url_length"] > 200.0
    assert features["path_length"] > 180.0
    assert features["digit_ratio"] > 0.0


# 7. Query Parameters
def test_multiple_query_parameters(extractor):
    url = "https://example.com/verify?user_id=12345&token=abcde&redirect=https%3A%2F%2Fother.com&step=2"
    features = extractor.extract_features(url)
    assert features["num_query_params"] == 4.0
    assert features["query_length"] > 40.0
    assert features["has_url_encoding"] == 1.0
    assert features["suspicious_keyword_count"] >= 1.0  # 'verify'


# 8. Encoded URLs (Percent-encoding)
def test_percent_encoded_url(extractor):
    url = "https://example.com/path%20with%20spaces/page%3Fid%3D99"
    features = extractor.extract_features(url)
    assert features["has_url_encoding"] == 1.0
    assert features["num_special_chars"] >= 1.0


# 9. Explicit Non-standard Port
def test_explicit_port(extractor):
    url = "https://example.com:8443/api/v1"
    features = extractor.extract_features(url)
    assert features["has_explicit_port"] == 1.0


# 10. User Information in URL
def test_userinfo_in_url(extractor):
    url = "http://admin:secret123@example.com/dashboard"
    features = extractor.extract_features(url)
    assert features["has_user_info"] == 1.0
    assert features["num_special_chars"] >= 1.0  # '@'


# 11. Malformed and Scheme-less URLs
def test_schemeless_url(extractor):
    url = "example.com/login/verify"
    features = extractor.extract_features(url)
    assert features["hostname_length"] == len("example.com")
    assert features["suspicious_keyword_count"] >= 2.0  # 'login', 'verify'
    assert features["has_https"] == 0.0


def test_severely_malformed_url(extractor):
    url = "htt%ps:///??invalid@@::path"
    features = extractor.extract_features(url)
    assert isinstance(features, dict)
    assert len(features) == len(extractor.FEATURE_NAMES)
    for k, v in features.items():
        assert isinstance(v, (int, float))


# 12. Empty and None Inputs
def test_empty_string(extractor):
    features = extractor.extract_features("")
    assert features["url_length"] == 0.0
    assert features["digit_ratio"] == 0.0
    assert sum(features.values()) == 0.0


def test_none_input(extractor):
    features = extractor.extract_features(None)
    assert isinstance(features, dict)
    assert len(features) == 18
    assert features["url_length"] == 0.0


def test_whitespace_only_input(extractor):
    features = extractor.extract_features("    ")
    assert features["url_length"] == 0.0


# 13. Unsupported URL Schemes
def test_unsupported_schemes(extractor):
    for scheme_url in ["data:text/html;base64,PHNjcmlwdD4=", "javascript:alert(1)", "ftp://files.example.org"]:
        features = extractor.extract_features(scheme_url)
        assert isinstance(features, dict)
        assert len(features) == 18
        assert features["url_length"] == len(scheme_url)


# 14. Domain Group Extraction (for GroupKFold)
def test_domain_group_extraction(extractor):
    assert extractor.extract_domain_group("https://sub.portal.example.com/test") == "example.com"
    assert extractor.extract_domain_group("http://example.org/path") == "example.org"
    assert extractor.extract_domain_group("http://192.0.2.1/path") == "ip_192.0.2.1"
    assert extractor.extract_domain_group("") == "unknown_domain"


# 15. Zero Network Request Guarantee
def test_zero_network_calls_guarantee(extractor):
    """
    Simulates a network-blocked sandbox by patching socket.create_connection,
    socket.getaddrinfo, and urllib.request.urlopen.
    Verifies that feature extraction executes 100% offline without attempting any connection.
    """
    def block_network(*args, **kwargs):
        raise AssertionError("Network call attempted during URL feature extraction!")

    with patch("socket.create_connection", side_effect=block_network), \
         patch("socket.getaddrinfo", side_effect=block_network), \
         patch("urllib.request.urlopen", side_effect=block_network):
        
        # Test a diverse suite of URLs under strict network lockdown
        test_suite = [
            "https://www.example.com",
            "http://sub.portal.fine-govpay.traffic.org/verify?token=123",
            "http://192.0.2.100:8080/login",
            "https://xn--e1afmkfd.example.com",
            "ftp://anonymous@files.example.net/download",
        ]
        for url in test_suite:
            features = extractor.extract_features(url)
            group = extractor.extract_domain_group(url)
            assert isinstance(features, dict)
            assert isinstance(group, str)
            assert len(features) == 18
