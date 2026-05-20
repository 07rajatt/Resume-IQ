"""
Analysis Pipeline — Backend Engine
All NLP, ML, and matching logic runs here.
Pages only call run_full_analysis() and display results.
"""

import re
import os
import joblib
from utils.nlp_preprocessor import ResumePreprocessor, ResumeNER, run_nlp_pipeline
from utils.jd_analyser import JobDescriptionAnalyser
from utils.semantic_matcher import SemanticMatcher


def run_full_analysis(resume_text: str, jd_text: str) -> dict:
    """
    Master backend function.
    Takes raw resume + JD text, returns clean structured results.
    All NLP/ML processing is hidden here.
    """

    # ── 1. NLP: Parse Resume ──────────────────────────────────────────────────
    nlp_result   = run_nlp_pipeline(resume_text)
    entities     = nlp_result["entities"]
    preprocessing = nlp_result["preprocessing"]

    # ── 2. NLP: Parse JD ─────────────────────────────────────────────────────
    jd_analyser  = JobDescriptionAnalyser()
    jd_result    = jd_analyser.analyse(jd_text)

    # ── 3. Semantic Matching ──────────────────────────────────────────────────
    matcher      = SemanticMatcher()
    match_result = matcher.match(resume_text, jd_text)
    composite    = match_result["composite"]
    skill_overlap = match_result["skill_overlap"]
    exp_relevance = match_result["experience_relevance"]

    # ── 4. ML Employability Prediction ───────────────────────────────────────
    employability = _predict_employability(entities, match_result, jd_result)

    # ── 5. Build clean results dict for UI ───────────────────────────────────
    return {
        # Candidate profile
        "candidate": {
            "skills":          entities["all_skills"],
            "skills_by_cat":   entities["skills"],
            "education":       entities["education"],
            "experience":      entities["experience"],
            "certifications":  entities["certifications"],
            "contact":         entities["contact_info"],
            "skills_count":    entities["skills_count"],
        },
        # Job profile
        "job": {
            "role":            jd_result["role"]["detected_category"],
            "level":           jd_result["experience"]["level"],
            "required_skills": jd_result["skills"]["all_required_skills"],
            "preferred_skills":jd_result["skills"]["all_preferred_skills"],
            "soft_skills":     jd_result["skills"]["soft_skills"],
            "education_req":   jd_result["education"]["minimum_education"],
        },
        # Match scores
        "match": {
            "composite_pct":   composite["composite_pct"],
            "grade":           composite["grade"],
            "grade_color":     composite["grade_color"],
            "cosine_pct":      round(match_result["cosine_similarity"] * 100, 1),
            "skill_pct":       round(skill_overlap["score"] * 100, 1),
            "experience_pct":  round(exp_relevance["score"] * 100, 1),
        },
        # Skill gap
        "skill_gap": {
            "matched":         skill_overlap["required_matched"],
            "missing":         skill_overlap["required_missing"],
            "preferred_matched": skill_overlap["preferred_matched"],
            "req_match_pct":   skill_overlap["required_match_pct"],
        },
        # Employability
        "employability": employability,
        # Improvement tips
        "tips": _generate_tips(entities, skill_overlap, exp_relevance, employability),
    }


def _predict_employability(entities: dict, match_result: dict, jd_result: dict) -> dict:
    """Run ML model if available, else use rule-based scoring."""
    model_path = "employability_model.pkl"

    if os.path.exists(model_path):
        try:
            import pandas as pd
            artifacts   = joblib.load(model_path)
            model       = artifacts["model"]
            encoders    = artifacts["encoders"]
            FEATURES    = artifacts["features"]
            exp         = entities["experience"]
            years       = exp.get("years_of_experience") or 0

            # Build feature row with safe defaults
            def safe_encode(col, val, default=0):
                try:
                    return encoders[col].transform([val])[0]
                except Exception:
                    return default

            row = {
                "cgpa":                    7.0,
                "technical_skills_count":  min(entities["skills_count"], 8),
                "technical_skills_score":  min(entities["skills_count"] * 1.2, 10),
                "internship_months":       3 if exp.get("has_internship") else 0,
                "projects_count":          3,
                "certifications":          len(entities["certifications"]),
                "hackathons_participated": 0,
                "publications":            0,
                "communication_score":     7.0,
                "teamwork_score":          7.0,
                "problem_solving_score":   7.0,
                "resume_job_match_score":  match_result["cosine_similarity"],
                "graduation_year":         2023,
                "degree":                  safe_encode("degree", "B.Tech"),
                "branch":                  safe_encode("branch", "Computer Science"),
                "institution_tier":        safe_encode("institution_tier", "Private College"),
                "primary_skill":           safe_encode("primary_skill",
                                            entities["all_skills"][0] if entities["all_skills"] else "Python"),
                "target_role":             safe_encode("target_role",
                                            jd_result["role"]["detected_category"].split("/")[0].strip()),
            }
            X = pd.DataFrame([row])[FEATURES]
            prediction = model.predict(X)[0]
            probability = model.predict_proba(X)[0]
            emp_prob = round(probability[1] * 100, 1)

            return {
                "employable":   bool(prediction),
                "probability":  emp_prob,
                "source":       "ML Model (Ensemble Voting Classifier)",
                "label":        "Employable ✅" if prediction == 1 else "Needs Improvement ⚠️",
                "color":        "#22c55e" if prediction == 1 else "#ef4444",
            }
        except Exception:
            pass

    # Fallback: rule-based scoring
    score = (
        min(entities["skills_count"] / 8, 1.0) * 0.40 +
        match_result["skill_overlap"]["score"]  * 0.35 +
        match_result["experience_relevance"]["score"] * 0.25
    )
    employable = score > 0.50
    return {
        "employable":  employable,
        "probability": round(score * 100, 1),
        "source":      "Rule-based scoring",
        "label":       "Employable ✅" if employable else "Needs Improvement ⚠️",
        "color":       "#22c55e" if employable else "#ef4444",
    }


def _generate_tips(entities, skill_overlap, exp_relevance, employability) -> list[str]:
    """Generate actionable improvement tips based on analysis results."""
    tips = []
    missing = skill_overlap.get("required_missing", [])
    if missing:
        tips.append(f"📚 Learn missing required skills: **{', '.join(missing[:4])}**")
    if not entities["experience"].get("has_internship"):
        tips.append("🏢 Add internship experience — even a short one significantly boosts employability")
    if entities["skills_count"] < 5:
        tips.append("💻 Expand your skill set — aim for at least 5-6 technical skills")
    if len(entities["certifications"]) == 0:
        tips.append("🏆 Earn at least 1-2 industry certifications (AWS, Google, Microsoft)")
    if exp_relevance["score"] < 0.6:
        tips.append(f"📈 Your experience level ({exp_relevance['resume_level']}) doesn't fully align with the job ({exp_relevance['jd_level']})")
    if skill_overlap["score"] < 0.5:
        tips.append("📄 Tailor your resume keywords to better match the job description")
    if not tips:
        tips.append("🌟 Strong profile! Focus on highlighting achievements with measurable impact")
    return tips
