"""
Sri Lankan Government-Service Scenario Evaluation Script
GovLink Rescue AI | Team TriNex | InnovaX Agentic AI Competition

Evaluates the trained model against 15+ synthetic Sri Lankan scam scenarios,
including verified official services, fake GovPay notices, traffic-fine lures,
lookalike hostnames, and IP-based payment links.
"""
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.src.predictor import PhishingURLPredictor


SCENARIOS = [
    # 1. Verified Official Sri Lankan Government Portals
    {
        "category": "Verified Official Portal",
        "url": "https://www.gov.lk",
        "expected_risk": "LOW",
        "description": "Primary Sri Lankan Government Web Portal.",
    },
    {
        "category": "Verified Official Portal",
        "url": "https://gic.gov.lk/gic/",
        "expected_risk": "LOW",
        "description": "Government Information Centre (GIC) portal.",
    },
    {
        "category": "Verified Official Portal",
        "url": "https://dmt.gov.lk",
        "expected_risk": "LOW",
        "description": "Department of Motor Traffic (DMT) official site.",
    },
    {
        "category": "Verified Official Portal",
        "url": "https://www.police.lk",
        "expected_risk": "LOW",
        "description": "Official Sri Lanka Police website.",
    },
    {
        "category": "Verified Official Portal",
        "url": "https://eservices.railway.gov.lk",
        "expected_risk": "LOW",
        "description": "Sri Lanka Railways online seat reservation.",
    },

    # 2. Fictional GovPay & Traffic Fine Impersonation
    {
        "category": "GovPay Impersonation Scam",
        "url": "http://govpay-trafficfines-online.com/pay",
        "expected_risk": "HIGH",
        "description": "Fake GovPay fine payment domain using plain HTTP and keywords.",
    },
    {
        "category": "GovPay Impersonation Scam",
        "url": "http://govpay.lk.fine-portal.xyz/verify?user=7482",
        "expected_risk": "HIGH",
        "description": "Deceptive subdomain mimicking govpay.lk on .xyz TLD.",
    },
    {
        "category": "Traffic Fine Scam Notice",
        "url": "http://srilanka-police-fine-settlement.info/notice?id=94827",
        "expected_risk": "HIGH",
        "description": "SMS phishing link claiming urgent traffic penalty settlement.",
    },

    # 3. Lookalike Hostnames & Misleading Subdomains
    {
        "category": "Lookalike Subdomain",
        "url": "http://dmt.gov.lk.penalty-verify.net/login",
        "expected_risk": "HIGH",
        "description": "Lookalike hostname using official DMT prefix on attacker domain.",
    },
    {
        "category": "Misleading Subdomain",
        "url": "http://govpay.lk.free-cloud-host.org/payment/confirm",
        "expected_risk": "HIGH",
        "description": "Phishing kit hosted on third-party cloud subdomain.",
    },

    # 4. IP-Address Hostname Links
    {
        "category": "IP Address Hostname",
        "url": "http://192.0.2.45/govpay/payment",
        "expected_risk": "HIGH",
        "description": "Direct RFC 5737 IP address used for fraudulent payment landing page.",
    },

    # 5. Deeply Nested & Obfuscated URLs
    {
        "category": "Obfuscated / Long URL",
        "url": "http://govpay.service.verify-fine.lk.secureserver-notice.com/action/update/session?token=847294829482&redirect=https%3A%2F%2Fgov.lk",
        "expected_risk": "HIGH",
        "description": "Excessively long URL with multiple dots, hyphens, and redirect parameters.",
    },

    # 6. Encoded & Punycode Hostnames
    {
        "category": "Punycode Homograph",
        "url": "http://xn--g0v-ppa.example.com/portal/fine",
        "expected_risk": "HIGH",
        "description": "Punycode lookalike simulating 'gov' via IDN encoding.",
    },
    {
        "category": "Percent-Encoded URL",
        "url": "http://traffic-fine.example.com/%20%2F%3Flogin%3Dtrue%26verify%3D1",
        "expected_risk": "HIGH",
        "description": "Percent-encoded keyword parameter sequence.",
    },

    # 7. Legitimate-Looking Edge Case
    {
        "category": "Official Service with Non-Standard Port",
        "url": "https://www.treasury.gov.lk:8443/customs-clearance",
        "expected_risk": "SUSPICIOUS",
        "description": "Official government portal using an explicit administration port.",
    },
]


def run_evaluation():
    print("=" * 70)
    print("Sri Lankan Government Impersonation Scenario Evaluation")
    print("GovLink Rescue AI | Team TriNex | InnovaX 1.0")
    print("=" * 70)

    predictor = PhishingURLPredictor()
    results = []

    print(f"\nEvaluating {len(SCENARIOS)} synthetic scenarios...\n")
    print(f"{'Category':<28} | {'Risk Tier':<10} | {'Prob':<6} | {'URL'}")
    print("-" * 75)

    for sc in SCENARIOS:
        res = predictor.predict(sc["url"])
        results.append({
            "category": sc["category"],
            "url": sc["url"],
            "description": sc["description"],
            "expected_risk": sc["expected_risk"],
            "predicted_risk": res["risk_tier"],
            "phishing_probability": res["phishing_probability"],
            "classification": res["classification"],
            "contributing_factors": res["contributing_factors"],
        })
        print(f"{sc['category'][:26]:<28} | [{res['risk_tier']:<8}] | {res['phishing_probability']:<6.4f} | {sc['url'][:35]}")

    # Summary
    report_path = PROJECT_ROOT / "machine_learning" / "reports" / "sri_lankan_scenarios_report.json"
    with open(report_path, "w") as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 70)
    print(f"Scenario evaluation report saved to {report_path}")
    print("CRITICAL NOTE: These synthetic scenarios evaluate behavioral adaptability to")
    print("regional Sri Lankan phishing patterns, but cannot establish real-world statistical")
    print("accuracy. Official verification must be coupled with verified service registries.")
    print("=" * 70)


if __name__ == "__main__":
    run_evaluation()
