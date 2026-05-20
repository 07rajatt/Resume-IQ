import streamlit as st
from utils.pipeline import run_full_analysis

st.set_page_config(page_title="Job Description", page_icon="💼", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Space Grotesk', sans-serif; }
    .stApp { background: #0a0a0f; color: #e8e8f0; }
    .page-header { padding: 2rem 0 1rem; border-bottom: 1px solid #2a2a3a; margin-bottom: 2rem; }
    .page-header h1 { color: #a78bfa; font-size: 2rem; font-weight: 700; }
    .page-header p { color: #9090b0; margin-top: 0.3rem; }
    .info-box { background: #12121a; border: 1px solid #2a2a3a; border-radius: 12px; padding: 1.25rem; }
    div[data-testid="stButton"] button { background: linear-gradient(135deg, #7c3aed, #9b59b6);
        color: white; border: none; border-radius: 10px; padding: 0.75rem 2rem;
        font-weight: 600; width: 100%; transition: all 0.3s ease; }
    div[data-testid="stButton"] button:hover { transform: translateY(-2px); }
    div[data-testid="stButton"] button:disabled { opacity: 0.4; }
</style>
""", unsafe_allow_html=True)

if not st.session_state.get("resume_text"):
    st.error("⚠️ Please upload your resume first.")
    if st.button("← Upload Resume"):
        st.switch_page("pages/1_Upload_Resume.py")
    st.stop()

st.markdown("""
<div class="page-header">
    <h1>💼 Step 2 — Paste Job Description</h1>
    <p>We'll analyse the role and match it against your resume</p>
</div>""", unsafe_allow_html=True)

col_back, _ = st.columns([1, 5])
with col_back:
    if st.button("← Back"):
        st.switch_page("pages/1_Upload_Resume.py")

col1, col2 = st.columns([3, 2])

with col1:
    jd_text = st.text_area(
        "Paste the full job description here:",
        height=380,
        value=st.session_state.get("jd_text", ""),
        placeholder="""Example:
Software Engineer — ML Platform | 3-5 Years Experience

Responsibilities:
- Build scalable ML pipelines using Python and TensorFlow
- Deploy models on AWS using Docker and Kubernetes
- Develop REST APIs using FastAPI

Required Skills: Python, TensorFlow, AWS, Docker, PostgreSQL
Preferred Skills: Spark, React, Kafka
Education: B.Tech in Computer Science"""
    )

with col2:
    st.markdown("""
    <div class="info-box">
        <h4 style="color:#a78bfa">💡 What we analyse</h4>
        <ul style="color:#9090b0;font-size:0.88rem;line-height:2;padding-left:1.2rem">
            <li>Role category & seniority level</li>
            <li>Required vs preferred skills</li>
            <li>Education requirements</li>
            <li>Key responsibilities</li>
            <li>Match against your resume</li>
        </ul>
    </div>
    <div class="info-box" style="margin-top:1rem">
        <h4 style="color:#a78bfa">⚡ Tips</h4>
        <ul style="color:#9090b0;font-size:0.88rem;line-height:2;padding-left:1.2rem">
            <li>Paste the complete JD for best results</li>
            <li>Include the skills section</li>
            <li>Include experience requirements</li>
        </ul>
    </div>""", unsafe_allow_html=True)

st.markdown("---")
col_a, col_b, col_c = st.columns([1, 2, 1])
with col_b:
    analyse = st.button("🔍 Analyse & Match →", disabled=not bool(jd_text and jd_text.strip()), key="analyse")

if analyse and jd_text and jd_text.strip():
    st.session_state.jd_text = jd_text
    with st.spinner("⚙️ Running analysis... (this takes a few seconds)"):
        try:
            result = run_full_analysis(st.session_state.resume_text, jd_text)
            st.session_state.analysis_result = result
            st.success("✅ Analysis complete!")
            st.switch_page("pages/3_Results.py")
        except Exception as e:
            st.error(f"Analysis error: {str(e)}")
