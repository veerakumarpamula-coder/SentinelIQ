import re
from urllib.parse import urlparse


SUSPICIOUS_KEYWORDS = [
    "login", "verify", "account", "secure",
    "update", "password", "bank", "confirm"
]


def analyze_url(url):
    url = str(url).strip()

    if not url:
        return {
            "url": url,
            "risk_score": 0,
            "risk_level": "Unknown",
            "findings": ["No URL provided."]
        }

    candidate = url if "://" in url else "https://" + url
    parsed = urlparse(candidate)

    hostname = parsed.hostname or ""
    findings = []
    score = 0

    if parsed.scheme != "https":
        findings.append("URL does not use HTTPS.")
        score += 20

    if not hostname or "." not in hostname:
        findings.append("Invalid or unusual hostname.")
        score += 30

    if hostname and re.match(r"^\d{1,3}(\.\d{1,3}){3}$", hostname):
        findings.append("URL uses an IP address instead of a domain.")
        score += 30

    if len(url) > 100:
        findings.append("Unusually long URL.")
        score += 10

    if "@" in url:
        findings.append("URL contains an @ symbol.")
        score += 25

    if hostname.count("-") >= 3:
        findings.append("Domain contains multiple hyphens.")
        score += 15

    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword in url.lower():
            findings.append(f"Contains suspicious keyword: {keyword}")
            score += 5

    score = min(score, 100)

    level = (
        "High" if score >= 60
        else "Medium" if score >= 30
        else "Low"
    )

    if not findings:
        findings.append("No basic suspicious URL patterns detected.")

    return {
        "url": url,
        "risk_score": score,
        "risk_level": level,
        "findings": findings
    }
