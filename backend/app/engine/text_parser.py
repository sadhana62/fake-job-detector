"""
Fake Job Detector — Rule-Based JD Analyzer
Extracts key fields from a job description using regex,
then scores it for likelihood of being fake.
"""

import re
from dataclasses import dataclass, field
from typing import Optional


# ─── Configuration ──────────────────────────────────────────────

RED_FLAG_PHRASES = [
    r"guaranteed\s+income",
    r"no\s+experience\s+(?:needed|required|necessary)",
    r"unlimited\s+(?:income|earning|money)",
    r"(?:pay|registration|processing)\s+fee",
    r"upfront\s+(?:payment|cost|fee|charge)",
    r"wire\s+transfer",
    r"western\s+union",
    r"money\s+order",
    r"too\s+good\s+to\s+be\s+true",
    r"(?:urgent|immediate)\s+hiring",
    r"work\s+from\s+home.*\$\d{4,}",
    r"earn\s+\$?\d+k?\s*(?:per|a|/)\s*(?:day|week)",
    r"no\s+interview",
    r"congratulations.*(?:selected|chosen|hired)",
    r"send\s+(?:your\s+)?(?:bank|account)\s+(?:details|info)",
    r"(?:click|visit)\s+(?:here|this\s+link)\s+to\s+(?:apply|register)",
    r"multi[- ]?level\s+marketing",
    r"mlm",
    r"(?:copy|paste|data\s+entry)\s+(?:job|work|position)",
    r"(?:personal|bank)\s+(?:details|information)\s+required",
    r"investment\s+(?:required|needed|opportunity)",
    r"whatsapp\s+(?:us|me|to\s+apply)",
]

KNOWN_SKILLS = [
    "python", "java", "javascript", "typescript", "c\\+\\+", "c#",
    "sql", "nosql", "mongodb", "postgresql", "mysql",
    "react", "angular", "vue", "node\\.?js", "django", "flask", "spring",
    "aws", "azure", "gcp", "docker", "kubernetes",
    "machine learning", "deep learning", "nlp", "data science",
    "excel", "power bi", "tableau",
    "git", "ci/cd", "agile", "scrum",
    "html", "css", "rest api", "graphql",
    "communication", "leadership", "problem solving", "teamwork",
    "project management", "analytical", "critical thinking",
    "salesforce", "sap", "jira", "confluence",
    "photoshop", "figma", "sketch", "illustrator",
    "accounting", "finance", "marketing", "sales",
    "tally", "gst", "taxation",
]


# ─── Data Classes ───────────────────────────────────────────────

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



# ─── Extraction ─────────────────────────────────────────────────

def extract_email(text: str) -> Optional[str]:
    match = re.search(
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text
    )
    return match.group(0) if match else None


def extract_website(text: str) -> Optional[str]:
    # Skip LinkedIn URLs — those are extracted separately
    urls = re.findall(
        r'(?:https?://)?(?:www\.)?[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}[^\s,;)]*', text
    )
    for url in urls:
        if "linkedin.com" not in url.lower():
            return url
    return None


def extract_linkedin(text: str) -> Optional[str]:
    match = re.search(
        r'(?:https?://)?(?:www\.)?linkedin\.com/(?:company|in|jobs)/[a-zA-Z0-9_./-]+',
        text, re.IGNORECASE
    )
    return match.group(0) if match else None


def extract_job_title(text: str) -> Optional[str]:
    # Try labeled patterns first
    patterns = [
        r'(?:Job\s*Title|Position|Role|Designation)\s*[:\-–]\s*(.+?)(?:\n|$)',
        r'(?:Hiring|Looking\s+for|Opening\s+for)\s*[:\-–]?\s*(?:a\s+)?(.+?)(?:\n|$)',
    ]
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE)
        if match:
            title = match.group(1).strip().rstrip('.')
            if 3 < len(title) < 80:
                return title

    # Fallback: first non-blank line that looks like a title
    for line in text.strip().split('\n')[:5]:
        line = line.strip().strip('#').strip('*').strip()
        if line and 3 < len(line) < 80 and not re.match(r'^https?://', line):
            return line
    return None


def extract_company_name(text: str) -> Optional[str]:
    patterns = [
        r'(?:Company|Organization|Employer|Firm|About)\s*[:\-–]\s*(.+?)(?:\n|$)',
        r'(?:at|@)\s+([A-Z][A-Za-z0-9&.\' ]{2,40})(?:\s+is|\s+are|\s*,|\s*\n)',
        r'([A-Z][A-Za-z0-9&.\' ]{2,40})\s+is\s+(?:hiring|looking|seeking|recruiting)',
    ]
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE if 'Company' in p else 0)
        if match:
            name = match.group(1).strip().rstrip('.')
            if 2 < len(name) < 60:
                return name
    return None


def extract_location(text: str) -> Optional[str]:
    patterns = [
        r'(?:Location|Based\s+in|City|Work\s+Location|Office|Headquarters|HQ)\s*[:\-–]\s*(.+?)(?:\n|$)',
        r'(?:Remote|Hybrid|On[- ]?site|In[- ]?office)\s*(?:[,\-–]\s*(.+?))?(?:\n|$)',
    ]
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE)
        if match:
            loc = (match.group(1) or match.group(0)).strip().rstrip('.')
            if len(loc) < 80:
                return loc
    return None


def extract_salary(text: str) -> Optional[str]:
    patterns = [
        # Labeled: "Salary: ..."
        r'(?:Salary|Compensation|CTC|Pay|Package|Stipend)\s*[:\-–]\s*(.+?)(?:\n|$)',
        # Currency ranges: $50,000 - $70,000 or ₹5,00,000 - 8,00,000
        r'[\$₹€£]\s*[\d,]+(?:k)?\s*[-–to]+\s*[\$₹€£]?\s*[\d,]+(?:k)?\s*(?:per\s+(?:annum|year|month|hour)|p\.?a\.?|LPA|CTC|/\s*(?:yr|year|month|hr|hour))?',
        # "XX LPA" style (India)
        r'\d+(?:\.\d+)?\s*[-–to]*\s*\d*(?:\.\d+)?\s*(?:LPA|lpa|Lakhs?\s+per\s+annum|CTC)',
    ]
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE)
        if match:
            sal = (match.group(1) if match.lastindex else match.group(0)).strip()
            if sal:
                return sal
    return None


def extract_experience(text: str) -> Optional[str]:
    patterns = [
        r'(?:Experience|Exp)\s*[:\-–]\s*(.+?)(?:\n|$)',
        r'(\d+)\s*[+]?\s*(?:to|[-–])\s*(\d+)\s*\+?\s*(?:years?|yrs?)',
        r'(\d+)\s*\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)',
        r'(?:Fresher|Entry\s+Level|0\s*[-–]\s*\d+\s*(?:years?|yrs?))',
    ]
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE)
        if match:
            return match.group(0).strip()
    return None


def extract_skills(text: str) -> list:
    found = set()
    text_lower = text.lower()
    for skill in KNOWN_SKILLS:
        if re.search(r'\b' + skill + r'\b', text_lower, re.IGNORECASE):
            # Clean up regex escapes for display
            found.add(skill.replace('\\', ''))
    return sorted(found)


def extract_red_flags(text: str) -> list:
    found = []
    for pattern in RED_FLAG_PHRASES:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            found.append(matches[0] if isinstance(matches[0], str) else pattern)
    return found


def extract_all(text: str) -> ExtractedInfo:
    return ExtractedInfo(
        company_name=extract_company_name(text),
        company_website=extract_website(text),
        linkedin_url=extract_linkedin(text),
        job_title=extract_job_title(text),
        location=extract_location(text),
        salary=extract_salary(text),
        experience=extract_experience(text),
        skills=extract_skills(text),
        contact_email=extract_email(text),
        red_flags=extract_red_flags(text),
    )



