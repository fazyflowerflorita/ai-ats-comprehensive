import re
from typing import Dict, List

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\+?\d[\d\s\-]{7,}\d")

def parse_resume_text(text: str, known_skills: List[str] = None) -> Dict[str, str]:
    known_skills = known_skills or []
    email_match = EMAIL_RE.search(text or "")
    phone_match = PHONE_RE.search(text or "")
    found = []
    low = (text or "").lower()
    for s in known_skills:
        if s.lower() in low:
            found.append(s)
    return {
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(0) if phone_match else "",
        "skills": list(sorted(set(found)))
    }
