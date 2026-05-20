# Resume IQ

An end-to-end AI-powered web application that analyzes resumes, matches them with job descriptions, predicts employability, and conducts AI-driven mock interviews using NLP, Machine Learning, and Large Language Models. 

---

## Features

* Resume Parsing (PDF, DOCX, TXT)
* NLP-based Resume Analysis
* Job Description Analysis
* Semantic Resume-JD Matching
* Employability Prediction using ML
* AI Mock Interview Generation
* Real-time Interview Feedback & Scoring
* Skill Gap Analysis
* Interactive Streamlit Dashboard

---

# Tech Stack

| Layer            | Technology                     |
| ---------------- | ------------------------------ |
| Frontend         | Streamlit                      |
| NLP              | NLTK, spaCy                    |
| Machine Learning | scikit-learn                   |
| AI/LLM           | NVIDIA NIM API (Llama 3.1 70B) |
| Resume Parsing   | pdfplumber, python-docx        |
| Data Processing  | pandas, numpy                  |
| Model Storage    | joblib                         |
| Environment      | python-dotenv                  |



---

# Project Architecture

```bash
ai-mock-interviewer/
│
├── app.py
│
├── pages/
│   ├── 1_Upload_Resume.py
│   ├── 2_Job_Description.py
│   ├── 3_Results.py
│   └── 4_Interview.py
│
├── utils/
│   ├── resume_parser.py
│   ├── nlp_preprocessor.py
│   ├── jd_analyser.py
│   ├── semantic_matcher.py
│   ├── pipeline.py
│   └── ai_interviewer.py
│
├── train_model.py
├── employability_model.pkl
├── placement_dataset.xlsx
└── requirements.txt
```



---

# Modules Overview

## 1. Resume Parser

Extracts text from uploaded resumes in:

* PDF
* DOCX
* TXT

### Libraries Used

* pdfplumber
* python-docx

---

## 2. NLP Preprocessor + NER

Processes resume text using:

* Tokenization
* Stopword Removal
* Lemmatization
* Named Entity Recognition

### Extracted Information

* Skills
* Education
* Experience
* Certifications
* Contact Details



---

## 3. Job Description Analyzer

Analyzes the job description to identify:

* Required Skills
* Preferred Skills
* Experience Level
* Soft Skills
* Responsibilities



---

## 4. Semantic Matcher

Implements:

* Custom TF-IDF Vectorization
* Cosine Similarity
* Skill Overlap Scoring
* Experience Relevance Scoring

### Composite Matching Formula

[
0.35 \times Cosine + 0.40 \times Skill + 0.25 \times Experience
]

### Match Grades

* Excellent
* Good
* Partial
* Low



---

# Employability Prediction

Machine learning pipeline trained using:

* Random Forest
* Gradient Boosting
* Logistic Regression

### Final Model

Ensemble Voting Classifier

### Performance

* Accuracy: 81.5%
* F1 Score: 87.2%
* ROC-AUC: 89.0%



---

# AI Mock Interviewer

Uses NVIDIA NIM API with:

* Llama 3.1 70B

### Features

* Resume-tailored questions
* Difficulty selection
* Answer evaluation
* Feedback generation
* Session summary



---

# User Workflow

```text
Upload Resume
      ↓
Resume Parsing
      ↓
Paste Job Description
      ↓
Resume-JD Matching
      ↓
Employability Prediction
      ↓
Skill Gap Analysis
      ↓
AI Mock Interview
      ↓
Feedback & Final Score
```



---

# Datasets Used

| Dataset               | Purpose                 |
| --------------------- | ----------------------- |
| Placement Dataset     | ML Model Training       |
| Kaggle Resume Dataset | NLP Validation          |
| Kaggle NER Dataset    | Entity Recognition      |
| Kaggle JD Dataset     | Job Description Testing |



---

# Installation

```bash
git clone <repository-url>

cd ai-mock-interviewer

pip install -r requirements.txt
```

---

# Run the Application

```bash
streamlit run app.py
```

---

# Future Enhancements

* Resume ATS Score
* Real-time Voice Interview
* Multilingual Resume Analysis
* AI-based Resume Improvement Suggestions
* Cloud Deployment

---

# Author

Rajat Singh B.Tech Computer Science And Engineering | Data Analysis Enthusiast Email: rajattsingh10@gmail.com 
