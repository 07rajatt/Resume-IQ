import re
import string

try:
    import nltk
    from nltk.tokenize import word_tokenize
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False

def ensure_nltk_data():
    if not NLTK_AVAILABLE:
        return False
    for pkg in ["punkt", "punkt_tab", "stopwords", "wordnet", "averaged_perceptron_tagger"]:
        try:
            nltk.data.find(f"tokenizers/{pkg}" if "punkt" in pkg else f"corpora/{pkg}")
        except LookupError:
            try:
                nltk.download(pkg, quiet=True)
            except Exception:
                pass
    return True

TECH_SKILLS = {
    "languages":  ["python", "java", "javascript", "typescript", "c++", "c#", "ruby",
                   "go", "rust", "swift", "kotlin", "scala", "r", "matlab", "php"],
    "frameworks": ["django", "flask", "fastapi", "spring", "react", "angular", "vue",
                   "tensorflow", "pytorch", "keras", "sklearn", "scikit-learn",
                   "pandas", "numpy", "spark", "hadoop", "kafka"],
    "cloud":      ["aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
                   "terraform", "ansible", "jenkins"],
    "databases":  ["mysql", "postgresql", "mongodb", "redis", "elasticsearch",
                   "oracle", "sqlite", "cassandra", "dynamodb"],
    "tools":      ["git", "github", "gitlab", "jira", "linux", "bash",
                   "tableau", "power bi", "excel", "figma"]
}

ALL_SKILLS = [s for skills in TECH_SKILLS.values() for s in skills]

EDUCATION_KEYWORDS = ["b.tech", "btech", "b.sc", "bsc", "bca", "mca", "m.tech",
    "mtech", "mba", "bachelor", "master", "phd", "diploma", "degree",
    "university", "college", "institute", "iit", "nit"]

CERTIFICATION_KEYWORDS = ["certified", "certification", "certificate", "aws certified",
    "google certified", "microsoft certified", "coursera", "udemy", "nptel"]


class ResumePreprocessor:
    def __init__(self):
        ensure_nltk_data()
        self.lemmatizer = WordNetLemmatizer() if NLTK_AVAILABLE else None
        self.stop_words = set(stopwords.words("english")) if NLTK_AVAILABLE else self._fallback_stopwords()
        self.stop_words.update(["resume", "curriculum", "vitae", "cv", "page",
                                "email", "phone", "address", "linkedin", "github"])

    def _fallback_stopwords(self):
        return {"i","me","my","we","our","you","he","she","it","they","them","the","a",
                "an","and","or","but","in","on","at","to","for","of","with","by","from",
                "is","are","was","were","be","been","have","has","had","do","does","did",
                "will","would","could","should","may","might","this","that","these","those","not"}

    def clean_text(self, text):
        text = text.lower()
        text = re.sub(r"http\S+|www\S+", "", text)
        text = re.sub(r"\S+@\S+", "", text)
        text = re.sub(r"[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]", "", text)
        text = re.sub(r"[^a-z0-9\s\.\-\+\#]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def tokenize(self, text):
        if NLTK_AVAILABLE:
            return word_tokenize(text)
        return text.split()

    def remove_stopwords(self, tokens):
        return [t for t in tokens if t not in self.stop_words and len(t) > 1]

    def normalize(self, tokens):
        return [t.strip(string.punctuation).lower()
                for t in tokens if t.strip(string.punctuation) and len(t.strip(string.punctuation)) > 1]

    def lemmatize(self, tokens):
        if self.lemmatizer:
            return [self.lemmatizer.lemmatize(t) for t in tokens]
        return tokens

    def preprocess(self, text):
        cleaned   = self.clean_text(text)
        tokens    = self.tokenize(cleaned)
        no_stop   = self.remove_stopwords(tokens)
        normalized = self.normalize(no_stop)
        lemmatized = self.lemmatize(normalized)
        return {
            "original_length":               len(text.split()),
            "cleaned_text":                  cleaned,
            "tokens":                        tokens,
            "tokens_count":                  len(tokens),
            "tokens_no_stopwords":           no_stop,
            "tokens_after_stopword_removal": len(no_stop),
            "normalized_tokens":             normalized,
            "lemmatized_tokens":             lemmatized,
            "final_token_count":             len(lemmatized),
            "noise_reduction_pct":           round((1 - len(lemmatized) / max(len(tokens), 1)) * 100, 1)
        }


class ResumeNER:
    def __init__(self):
        self.nlp = None
        if SPACY_AVAILABLE:
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                pass
        self.preprocessor = ResumePreprocessor()

    def extract_skills(self, text):
        text_lower = text.lower()
        found = {}
        for category, skills in TECH_SKILLS.items():
            matched = [s for s in skills if re.search(r"\b" + re.escape(s) + r"\b", text_lower)]
            if matched:
                found[category] = matched
        return found

    def extract_education(self, text):
        sentences = text.split(".")
        return [s.strip() for s in sentences
                if any(kw in s.lower() for kw in EDUCATION_KEYWORDS)
                and len(s.strip()) > 10][:5]

    def extract_experience(self, text):
        text_lower = text.lower()
        year_patterns = [r"(\d+)\+?\s*years?\s*of\s*experience",
                         r"(\d+)\+?\s*years?\s*experience"]
        years_found = []
        for p in year_patterns:
            years_found.extend([int(m) for m in re.findall(p, text_lower)])
        return {
            "years_of_experience": max(years_found) if years_found else None,
            "has_internship":      any(k in text_lower for k in ["internship", "intern"]),
            "action_verbs_found":  []
        }

    def extract_certifications(self, text):
        return [s.strip() for s in text.split(".")
                if any(kw in s.lower() for kw in CERTIFICATION_KEYWORDS)
                and len(s.strip()) > 5][:5]

    def extract_contact(self, text):
        email    = re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
        phone    = re.findall(r"[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]", text)
        linkedin = re.findall(r"linkedin\.com/in/[\w\-]+", text.lower())
        github   = re.findall(r"github\.com/[\w\-]+", text.lower())
        return {
            "email":    email[0]    if email    else None,
            "phone":    phone[0]    if phone    else None,
            "linkedin": linkedin[0] if linkedin else None,
            "github":   github[0]   if github   else None,
        }

    def extract_all(self, text):
        skills          = self.extract_skills(text)
        all_skills_flat = [s for cat in skills.values() for s in cat]
        return {
            "contact_info":  self.extract_contact(text),
            "skills":        skills,
            "all_skills":    all_skills_flat,
            "skills_count":  len(all_skills_flat),
            "education":     self.extract_education(text),
            "experience":    self.extract_experience(text),
            "certifications": self.extract_certifications(text),
        }


def run_nlp_pipeline(text: str) -> dict:
    preprocessor = ResumePreprocessor()
    ner          = ResumeNER()
    return {
        "preprocessing": preprocessor.preprocess(text),
        "entities":      ner.extract_all(text),
    }