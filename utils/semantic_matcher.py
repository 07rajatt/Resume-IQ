"""
Semantic Matching & Relevance Scoring Module — AI Mock Interviewer Research Framework
Handles: TF-IDF vectorization, cosine similarity, skill overlap scoring,
         experience relevance, composite weighted scoring, candidate ranking
"""

import re
import math
from collections import Counter
from typing import Optional
from utils.nlp_preprocessor import ResumePreprocessor, ALL_SKILLS
from utils.jd_analyser import JobDescriptionAnalyser

# ── TF-IDF Vectorizer (no external dependencies) ─────────────────────────────

class TFIDFVectorizer:
    """
    Lightweight TF-IDF implementation using only Python stdlib.
    Mirrors sklearn's TfidfVectorizer for research transparency.
    """

    def __init__(self):
        self.vocab = {}
        self.idf_scores = {}
        self.fitted = False

    def _tokenize(self, text: str) -> list[str]:
        return re.findall(r"\b[a-z][a-z0-9\+\#]{1,}\b", text.lower())

    def fit(self, documents: list[str]):
        """Learn vocabulary and IDF weights from a corpus."""
        N = len(documents)
        doc_freq = Counter()
        tokenized = []
        for doc in documents:
            tokens = set(self._tokenize(doc))
            tokenized.append(tokens)
            for t in tokens:
                doc_freq[t] += 1

        self.vocab = {term: idx for idx, term in enumerate(sorted(doc_freq.keys()))}
        self.idf_scores = {
            term: math.log((N + 1) / (freq + 1)) + 1
            for term, freq in doc_freq.items()
        }
        self.fitted = True
        return self

    def transform(self, text: str) -> dict[str, float]:
        """Convert text to a TF-IDF weighted sparse vector (dict)."""
        tokens = self._tokenize(text)
        tf = Counter(tokens)
        total = max(len(tokens), 1)
        vector = {}
        for term, count in tf.items():
            if term in self.idf_scores:
                tfidf = (count / total) * self.idf_scores[term]
                vector[term] = tfidf
        return vector

    def fit_transform(self, documents: list[str]) -> list[dict[str, float]]:
        self.fit(documents)
        return [self.transform(doc) for doc in documents]


# ── Cosine Similarity ─────────────────────────────────────────────────────────

def cosine_similarity(vec_a: dict, vec_b: dict) -> float:
    """Compute cosine similarity between two sparse TF-IDF vectors."""
    common = set(vec_a.keys()) & set(vec_b.keys())
    if not common:
        return 0.0
    dot_product = sum(vec_a[t] * vec_b[t] for t in common)
    mag_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
    mag_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return round(dot_product / (mag_a * mag_b), 4)


# ── Skill Overlap Scorer ──────────────────────────────────────────────────────

def skill_overlap_score(resume_skills: list[str], jd_required: list[str],
                         jd_preferred: list[str]) -> dict:
    """
    Compute weighted skill overlap between resume and JD.
    Required skills are weighted 2x over preferred skills.
    """
    resume_set   = set(s.lower() for s in resume_skills)
    required_set = set(s.lower() for s in jd_required)
    preferred_set = set(s.lower() for s in jd_preferred)

    req_matched  = resume_set & required_set
    pref_matched = resume_set & preferred_set
    req_missing  = required_set - resume_set
    pref_missing = preferred_set - resume_set

    # Weighted score: required = 2 pts each, preferred = 1 pt each
    max_score = (len(required_set) * 2) + len(preferred_set)
    raw_score = (len(req_matched) * 2) + len(pref_matched)
    normalized = round(raw_score / max_score, 4) if max_score > 0 else 0.0

    return {
        "score":              normalized,
        "required_matched":   sorted(req_matched),
        "preferred_matched":  sorted(pref_matched),
        "required_missing":   sorted(req_missing),
        "preferred_missing":  sorted(pref_missing),
        "required_match_pct": round(len(req_matched) / max(len(required_set), 1) * 100, 1),
        "preferred_match_pct": round(len(pref_matched) / max(len(preferred_set), 1) * 100, 1),
    }


# ── Experience Relevance Scorer ───────────────────────────────────────────────

def experience_relevance_score(resume_text: str, jd_exp_level: str,
                                 resume_years: Optional[int]) -> dict:
    """Score experience relevance based on level alignment."""
    level_map = {"Entry": 1, "Mid": 2, "Senior": 3, "Expert": 4, "Not specified": 0}
    jd_level_num = level_map.get(jd_exp_level, 0)

    # Infer resume level from years
    if resume_years is None:
        # Try to detect from text
        matches = re.findall(r"(\d+)\+?\s*years?\s*(?:of\s*)?experience", resume_text.lower())
        resume_years = int(matches[0]) if matches else 0

    if resume_years == 0:     resume_level_num = 1
    elif resume_years <= 2:   resume_level_num = 1
    elif resume_years <= 5:   resume_level_num = 2
    elif resume_years <= 8:   resume_level_num = 3
    else:                     resume_level_num = 4

    reverse_map = {1: "Entry", 2: "Mid", 3: "Senior", 4: "Expert", 0: "Unknown"}
    resume_level = reverse_map.get(resume_level_num, "Unknown")

    # Score: perfect match = 1.0, off by 1 = 0.7, off by 2 = 0.4, etc.
    if jd_level_num == 0:
        score = 0.8  # JD didn't specify — neutral
    else:
        diff = abs(jd_level_num - resume_level_num)
        score = max(0.0, 1.0 - (diff * 0.3))

    return {
        "score":         round(score, 4),
        "jd_level":      jd_exp_level,
        "resume_level":  resume_level,
        "resume_years":  resume_years,
        "alignment":     "Perfect match" if diff == 0 else
                         f"Off by {diff} level{'s' if diff > 1 else ''}"
                         if jd_level_num != 0 else "JD level not specified"
    }


# ── Composite Relevance Scorer ────────────────────────────────────────────────

WEIGHTS = {
    "cosine_similarity":   0.35,
    "skill_overlap":       0.40,
    "experience_relevance": 0.25,
}

def composite_score(cosine: float, skill: float, experience: float) -> dict:
    """Compute weighted composite relevance score."""
    weighted = (
        cosine     * WEIGHTS["cosine_similarity"] +
        skill      * WEIGHTS["skill_overlap"] +
        experience * WEIGHTS["experience_relevance"]
    )
    pct = round(weighted * 100, 1)

    if pct >= 75:   grade, color = "Excellent Match",  "#22c55e"
    elif pct >= 55: grade, color = "Good Match",       "#3b82f6"
    elif pct >= 35: grade, color = "Partial Match",    "#f59e0b"
    else:           grade, color = "Low Match",        "#ef4444"

    return {
        "composite_score":     round(weighted, 4),
        "composite_pct":       pct,
        "grade":               grade,
        "grade_color":         color,
        "cosine_contribution": round(cosine * WEIGHTS["cosine_similarity"] * 100, 1),
        "skill_contribution":  round(skill  * WEIGHTS["skill_overlap"]    * 100, 1),
        "exp_contribution":    round(experience * WEIGHTS["experience_relevance"] * 100, 1),
        "weights":             WEIGHTS,
    }


# ── Full Matching Pipeline ────────────────────────────────────────────────────

class SemanticMatcher:
    """
    End-to-end semantic matching between a resume and a job description.
    Implements the full pipeline described in Section D of the research paper.
    """

    def __init__(self):
        self.preprocessor  = ResumePreprocessor()
        self.jd_analyser   = JobDescriptionAnalyser()
        self.vectorizer    = TFIDFVectorizer()

    def match(self, resume_text: str, jd_text: str) -> dict:
        # 1. Preprocess both
        resume_proc = self.preprocessor.preprocess(resume_text)
        jd_proc     = self.preprocessor.preprocess(jd_text)

        resume_clean = " ".join(resume_proc["lemmatized_tokens"])
        jd_clean     = " ".join(jd_proc["lemmatized_tokens"])

        # 2. TF-IDF vectorization
        vectors = self.vectorizer.fit_transform([resume_clean, jd_clean])
        resume_vec, jd_vec = vectors[0], vectors[1]
        cosine = cosine_similarity(resume_vec, jd_vec)

        # 3. NER on both sides
        from utils.nlp_preprocessor import ResumeNER
        ner = ResumeNER()
        resume_entities = ner.extract_all(resume_text)
        jd_analysis     = self.jd_analyser.analyse(jd_text)

        resume_skills = resume_entities["all_skills"]
        jd_required   = jd_analysis["skills"]["all_required_skills"]
        jd_preferred  = jd_analysis["skills"]["all_preferred_skills"]

        # 4. Skill overlap
        skill_result = skill_overlap_score(resume_skills, jd_required, jd_preferred)

        # 5. Experience relevance
        resume_exp = resume_entities["experience"]
        exp_result = experience_relevance_score(
            resume_text,
            jd_analysis["experience"]["level"],
            resume_exp.get("years_of_experience")
        )

        # 6. Composite score
        composite = composite_score(cosine, skill_result["score"], exp_result["score"])

        # 7. Top matching terms (shared vocabulary)
        shared_terms = sorted(
            [(t, min(resume_vec.get(t, 0), jd_vec.get(t, 0)))
             for t in set(resume_vec) & set(jd_vec)],
            key=lambda x: x[1], reverse=True
        )[:15]

        return {
            "cosine_similarity":    cosine,
            "skill_overlap":        skill_result,
            "experience_relevance": exp_result,
            "composite":            composite,
            "top_shared_terms":     shared_terms,
            "resume_skills":        resume_skills,
            "resume_token_count":   resume_proc["final_token_count"],
            "jd_token_count":       jd_proc["final_token_count"],
            "jd_analysis":          jd_analysis,
            "resume_entities":      resume_entities,
        }

    def rank_candidates(self, resumes: list[dict], jd_text: str) -> list[dict]:
        """
        Rank multiple candidates against a single JD.
        Each resume dict: {"name": str, "text": str}
        Returns sorted list with scores.
        """
        ranked = []
        for resume in resumes:
            result = self.match(resume["text"], jd_text)
            ranked.append({
                "name":            resume["name"],
                "composite_score": result["composite"]["composite_pct"],
                "grade":           result["composite"]["grade"],
                "cosine_sim":      round(result["cosine_similarity"] * 100, 1),
                "skill_match":     round(result["skill_overlap"]["score"] * 100, 1),
                "exp_match":       round(result["experience_relevance"]["score"] * 100, 1),
                "skills_matched":  result["skill_overlap"]["required_matched"],
                "skills_missing":  result["skill_overlap"]["required_missing"],
                "full_result":     result,
            })
        return sorted(ranked, key=lambda x: x["composite_score"], reverse=True)
