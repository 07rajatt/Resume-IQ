"""
Job Description Analysis Module — AI Mock Interviewer Research Framework
Handles: JD parsing, requirement extraction, skill identification,
         experience level detection, role responsibility mapping
"""

import re
from typing import Optional
from utils.nlp_preprocessor import ResumePreprocessor, ALL_SKILLS, TECH_SKILLS, EDUCATION_KEYWORDS

# ── Domain Dictionaries ───────────────────────────────────────────────────────

EXPERIENCE_LEVELS = {
    "entry":      ["0-1 years", "0-2 years", "fresh graduate", "fresher", "entry level",
                   "entry-level", "junior", "graduate", "no experience required"],
    "mid":        ["2-4 years", "2-5 years", "3+ years", "mid level", "mid-level",
                   "intermediate", "associate"],
    "senior":     ["5+ years", "5-8 years", "senior", "lead", "6+ years", "7+ years"],
    "expert":     ["8+ years", "10+ years", "principal", "staff", "architect",
                   "director", "head of", "vp of"]
}

ROLE_CATEGORIES = {
    "Software Engineering":   ["software engineer", "software developer", "sde", "backend",
                                "frontend", "full stack", "fullstack", "web developer"],
    "Data Science / ML":      ["data scientist", "machine learning", "ml engineer", "ai engineer",
                                "deep learning", "data analyst", "nlp engineer"],
    "DevOps / Cloud":         ["devops", "cloud engineer", "site reliability", "sre",
                                "infrastructure", "platform engineer"],
    "Product / Management":   ["product manager", "project manager", "scrum master",
                                "business analyst", "program manager"],
    "Design / UX":            ["ui designer", "ux designer", "product designer",
                                "graphic designer", "ui/ux"],
    "Data Engineering":       ["data engineer", "etl", "pipeline", "spark", "hadoop",
                                "big data", "warehouse"],
}

SOFT_SKILLS = [
    "communication", "teamwork", "leadership", "problem solving", "critical thinking",
    "collaboration", "time management", "adaptability", "creativity", "attention to detail",
    "analytical", "interpersonal", "presentation", "negotiation", "mentoring"
]

RESPONSIBILITY_VERBS = [
    "design", "develop", "build", "implement", "maintain", "deploy", "test",
    "architect", "optimize", "collaborate", "lead", "manage", "review", "mentor",
    "analyse", "analyze", "integrate", "deliver", "support", "create", "own"
]

EDUCATION_REQUIREMENTS = {
    "bachelor": ["b.tech", "bachelor", "undergraduate", "b.e", "bsc", "bca", "b.sc"],
    "master":   ["m.tech", "master", "postgraduate", "msc", "mca", "mba", "m.e"],
    "phd":      ["ph.d", "phd", "doctorate", "doctoral"]
}


# ── Job Description Analyser ──────────────────────────────────────────────────

class JobDescriptionAnalyser:
    """
    Analyses job descriptions using the same NLP pipeline as resumes
    for consistent representation and comparison (as per research framework).
    """

    def __init__(self):
        self.preprocessor = ResumePreprocessor()

    # ── Preprocessing (mirrors resume pipeline) ───────────────────────────────
    def preprocess(self, jd_text: str) -> dict:
        """Apply the same NLP pipeline used for resumes."""
        return self.preprocessor.preprocess(jd_text)

    # ── Role Detection ────────────────────────────────────────────────────────
    def detect_role_category(self, text: str) -> dict:
        text_lower = text.lower()
        matches = {}
        for category, keywords in ROLE_CATEGORIES.items():
            found = [kw for kw in keywords if kw in text_lower]
            if found:
                matches[category] = found
        # Pick best match by keyword count
        if matches:
            best = max(matches, key=lambda k: len(matches[k]))
            return {"detected_category": best, "all_matches": matches}
        return {"detected_category": "General / Other", "all_matches": {}}

    # ── Experience Level ──────────────────────────────────────────────────────
    def detect_experience_level(self, text: str) -> dict:
        text_lower = text.lower()
        detected = {}
        for level, indicators in EXPERIENCE_LEVELS.items():
            found = [ind for ind in indicators if ind in text_lower]
            if found:
                detected[level] = found
        # Extract raw year patterns
        year_patterns = re.findall(r"(\d+)\+?\s*[-–to]*\s*(\d*)\s*years?", text_lower)
        raw_years = []
        for match in year_patterns:
            if match[0]:
                raw_years.append(int(match[0]))

        level = "Not specified"
        if detected:
            priority = ["entry", "mid", "senior", "expert"]
            for p in priority:
                if p in detected:
                    level = p.title()
                    break
        elif raw_years:
            avg = sum(raw_years) / len(raw_years)
            if avg <= 2:   level = "Entry"
            elif avg <= 5: level = "Mid"
            elif avg <= 8: level = "Senior"
            else:          level = "Expert"

        return {
            "level": level,
            "detected_indicators": detected,
            "year_mentions": raw_years
        }

    # ── Required Skills ───────────────────────────────────────────────────────
    def extract_required_skills(self, text: str) -> dict:
        text_lower = text.lower()
        required, preferred = {}, {}

        # Find "required" and "preferred" sections
        req_section = ""
        pref_section = ""
        req_match = re.search(r"(required|must.have|mandatory)(.*?)(preferred|nice.to.have|good.to.have|$)",
                               text_lower, re.DOTALL)
        pref_match = re.search(r"(preferred|nice.to.have|good.to.have)(.*?)($)",
                                text_lower, re.DOTALL)
        req_section  = req_match.group(2)  if req_match  else text_lower
        pref_section = pref_match.group(2) if pref_match else ""

        for category, skills in TECH_SKILLS.items():
            req_found  = [s for s in skills if re.search(r"\b" + re.escape(s) + r"\b", req_section)]
            pref_found = [s for s in skills if re.search(r"\b" + re.escape(s) + r"\b", pref_section)]
            if req_found:  required[category]  = req_found
            if pref_found: preferred[category] = pref_found

        # Soft skills
        soft_found = [s for s in SOFT_SKILLS if s in text_lower]

        all_req  = [s for cat in required.values()  for s in cat]
        all_pref = [s for cat in preferred.values() for s in cat]

        return {
            "required_skills":          required,
            "preferred_skills":         preferred,
            "soft_skills":              soft_found,
            "all_required_skills":      all_req,
            "all_preferred_skills":     all_pref,
            "total_required_count":     len(all_req),
            "total_preferred_count":    len(all_pref),
        }

    # ── Education Requirements ────────────────────────────────────────────────
    def extract_education_requirements(self, text: str) -> dict:
        text_lower = text.lower()
        found = {}
        for level, keywords in EDUCATION_REQUIREMENTS.items():
            if any(kw in text_lower for kw in keywords):
                found[level] = True
        min_edu = "Not specified"
        if "phd"      in found: min_edu = "PhD"
        elif "master" in found: min_edu = "Master's degree"
        elif "bachelor" in found: min_edu = "Bachelor's degree"
        return {"minimum_education": min_edu, "levels_found": list(found.keys())}

    # ── Responsibilities ──────────────────────────────────────────────────────
    def extract_responsibilities(self, text: str) -> list[str]:
        """Extract bullet-point responsibilities from the JD."""
        lines = text.split("\n")
        responsibilities = []
        for line in lines:
            line = line.strip()
            # Common bullet indicators
            if re.match(r"^[-•*▪→✓]\s+", line) or re.match(r"^\d+[.)]\s+", line):
                clean = re.sub(r"^[-•*▪→✓\d.)]+\s*", "", line).strip()
                if clean and len(clean) > 15:
                    responsibilities.append(clean)
            # Lines starting with action verbs
            elif any(line.lower().startswith(v) for v in RESPONSIBILITY_VERBS):
                if len(line) > 20:
                    responsibilities.append(line)
        return responsibilities[:12]

    # ── Salary / Benefits ─────────────────────────────────────────────────────
    def extract_compensation(self, text: str) -> dict:
        salary_patterns = [
            r"[\$₹£€]\s*[\d,]+\s*[-–to]*\s*[\$₹£€]?\s*[\d,]*\s*(k|lpa|lakh|per annum|annually|per year)?",
            r"[\d,]+\s*(k|lpa|lakh)\s*([-–to]*\s*[\d,]+\s*(k|lpa|lakh))?",
            r"(competitive|negotiable|as per industry|market standard)"
        ]
        for pattern in salary_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return {"mentioned": True, "details": match.group(0).strip()}
        return {"mentioned": False, "details": None}

    # ── Full Analysis ─────────────────────────────────────────────────────────
    def analyse(self, jd_text: str) -> dict:
        """Run the complete JD analysis pipeline."""
        preprocessing   = self.preprocess(jd_text)
        role            = self.detect_role_category(jd_text)
        experience      = self.detect_experience_level(jd_text)
        skills          = self.extract_required_skills(jd_text)
        education       = self.extract_education_requirements(jd_text)
        responsibilities = self.extract_responsibilities(jd_text)
        compensation    = self.extract_compensation(jd_text)

        # Structured feature vector (for semantic matching module)
        feature_vector = {
            "role_category":        role["detected_category"],
            "experience_level":     experience["level"],
            "required_skills":      skills["all_required_skills"],
            "preferred_skills":     skills["all_preferred_skills"],
            "soft_skills":          skills["soft_skills"],
            "min_education":        education["minimum_education"],
            "responsibilities":     responsibilities,
            "total_skills_required": skills["total_required_count"],
            "preprocessed_tokens":  preprocessing["lemmatized_tokens"]
        }

        return {
            "preprocessing":    preprocessing,
            "role":             role,
            "experience":       experience,
            "skills":           skills,
            "education":        education,
            "responsibilities": responsibilities,
            "compensation":     compensation,
            "feature_vector":   feature_vector,
            "word_count":       len(jd_text.split())
        }
