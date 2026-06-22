import re
from dataclasses import dataclass,field
from typing import Optional


@dataclass
class ExtractedInfo:
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    linkedin_url: Optional[str] = None
    job_title: Optional[str] = None
    location: Optional[str] = None
    salary: Optional[str] = None
    experience: Optional[str] = None
    skills: list = field(default_factory=list)
    contact_email: Optional[str] = None
    red_flags: list = field(default_factory=list)


FREE_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "aol.com", "mail.com", "protonmail.com", "yandex.com",
    "rediffmail.com", "zoho.com", "icloud.com", "gmx.com",
}

@dataclass
class SuspicionScore:
    total: int = 0
    reasons: list = field(default_factory=list)
    verdict: str = "Unknown"




def score_suspicion(info: ExtractedInfo, raw_text: str) -> SuspicionScore:
    score = SuspicionScore()

    # --- Red flags found ---
    if info.red_flags:
        pts = len(info.red_flags) * 3
        score.total += pts
        score.reasons.append(f"+{pts}  Red flag phrases found: {info.red_flags}")

    # --- Missing fields ---
    if not info.company_name:
        score.total += 2
        score.reasons.append("+2   No company name detected")

    if not info.company_website:
        score.total += 2
        score.reasons.append("+2   No company website found")

    if not info.linkedin_url:
        score.total += 1
        score.reasons.append("+1   No LinkedIn URL")

    if not info.job_title:
        score.total += 2
        score.reasons.append("+2   No clear job title")

    if not info.location:
        score.total += 1
        score.reasons.append("+1   No location specified")

    if not info.salary:
        # Missing salary is common in real jobs too — low weight
        score.total += 0
        score.reasons.append("+0   No salary info (common even in legit jobs)")

    if not info.experience:
        score.total += 1
        score.reasons.append("+1   No experience requirement mentioned")

    if not info.skills or len(info.skills) < 2:
        score.total += 2
        score.reasons.append("+2   Few or no specific skills mentioned")

    # --- Email analysis ---
    if info.contact_email:
        domain = info.contact_email.split('@')[1].lower()
        if domain in FREE_EMAIL_DOMAINS:
            score.total += 3
            score.reasons.append(f"+3   Free email domain used: {domain}")
    else:
        score.total += 1
        score.reasons.append("+1   No contact email")

    # --- Text quality signals ---
    if len(raw_text.strip()) < 100:
        score.total += 3
        score.reasons.append("+3   Very short JD (< 100 chars)")

    excessive_caps = len(re.findall(r'\b[A-Z]{4,}\b', raw_text))
    if excessive_caps > 5:
        score.total += 2
        score.reasons.append(f"+2   Excessive caps-lock words ({excessive_caps} found)")

    exclamation_count = raw_text.count('!')
    if exclamation_count > 5:
        score.total += 2
        score.reasons.append(f"+2   Too many exclamation marks ({exclamation_count})")

    # Unrealistic salary check
    if info.salary:
        numbers = re.findall(r'[\d,]+', info.salary.replace(',', ''))
        for n in numbers:
            try:
                val = int(n)
                if val > 500000 and '$' in info.salary:
                    score.total += 2
                    score.reasons.append(f"+2   Unusually high salary: {info.salary}")
                    break
            except ValueError:
                pass

    # --- Verdict ---
    if score.total <= 3:
        score.verdict = "LOW RISK — Looks legitimate"
    elif score.total <= 7:
        score.verdict = "MEDIUM RISK — Some concerns, verify manually"
    elif score.total <= 12:
        score.verdict = "HIGH RISK — Likely fake or scam"
    else:
        score.verdict = "VERY HIGH RISK — Almost certainly fake"

    return score


