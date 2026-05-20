import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="AI Mock Interviewer", page_icon="🎯",
                   layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Space Grotesk', sans-serif; }
    .stApp { background: #0a0a0f; color: #e8e8f0; }
    .hero { text-align: center; padding: 3rem 0 2rem; }
    .hero h1 { font-size: 3.2rem; font-weight: 700;
        background: linear-gradient(135deg, #7c3aed, #a78bfa, #c4b5fd);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        letter-spacing: -1px; margin-bottom: 0.5rem; }
    .hero p { color: #9090b0; font-size: 1.1rem; }
    .step-card { background: #12121a; border: 1px solid #2a2a3a; border-radius: 16px;
        padding: 1.75rem; text-align: center; transition: all 0.3s ease; }
    .step-card:hover { border-color: #7c3aed; transform: translateY(-4px);
        box-shadow: 0 8px 32px rgba(124,58,237,0.2); }
    .step-card .num { font-size: 2.5rem; margin-bottom: 0.75rem; }
    .step-card h3 { color: #e8e8f0; font-size: 1.1rem; margin-bottom: 0.5rem; }
    .step-card p { color: #9090b0; font-size: 0.88rem; line-height: 1.6; }
    .status-bar { background: #12121a; border: 1px solid #2a2a3a;
        border-radius: 12px; padding: 1rem 1.5rem; margin: 1rem 0; }
    div[data-testid="stButton"] button { background: linear-gradient(135deg, #7c3aed, #9b59b6);
        color: white; border: none; border-radius: 10px; padding: 0.75rem 2rem;
        font-weight: 600; width: 100%; transition: all 0.3s ease; }
    div[data-testid="stButton"] button:hover { transform: translateY(-2px); }
    div[data-testid="stButton"] button:disabled { opacity: 0.4; transform: none; }
</style>
""", unsafe_allow_html=True)

if not os.getenv("NVIDIA_KEY"):
    st.error("⚠️ **NVIDIA_KEY** not set. Add it to your `.env` file and restart.")
    st.stop()

for key, val in [("resume_text", None), ("resume_name", None), ("jd_text", None),
                 ("analysis_result", None), ("interview_type", None), ("questions_answered", 0)]:
    if key not in st.session_state:
        st.session_state[key] = val

st.markdown("""
<div class="hero">
    <h1>🎯 AI Mock Interviewer</h1>
    <p>Upload your resume · Get AI-powered analysis · Practice tailored interviews</p>
</div>""", unsafe_allow_html=True)

if st.session_state.resume_name:
    r = st.session_state.analysis_result
    st.markdown(f"""
    <div class="status-bar">
        <span style="color:#9090b0">Resume: </span><strong style="color:#a78bfa">{st.session_state.resume_name}</strong>
        &nbsp;&nbsp;|&nbsp;&nbsp;
        <span style="color:#9090b0">Match Score: </span>
        <strong style="color:#a78bfa">{r['match']['composite_pct']}%</strong>
        &nbsp;&nbsp;|&nbsp;&nbsp;
        <span style="color:#9090b0">Employability: </span>
        <strong style="color:{r['employability']['color']}">{r['employability']['label']}</strong>
    </div>""" if r else f"""
    <div class="status-bar">
        <span style="color:#9090b0">Resume: </span><strong style="color:#a78bfa">{st.session_state.resume_name}</strong>
        &nbsp;&nbsp;|&nbsp;&nbsp;<span style="color:#9090b0">Paste a job description to see your analysis</span>
    </div>""", unsafe_allow_html=True)

st.markdown("---")
c1, c2, c3 = st.columns(3)

with c1:
    done1 = bool(st.session_state.resume_text)
    st.markdown(f"""
    <div class="step-card">
        <div class="num">{'✅' if done1 else '📄'}</div>
        <h3>Step 1 — Upload Resume</h3>
        <p>Upload PDF, DOCX or paste text. We extract your skills, experience and profile.</p>
    </div>""", unsafe_allow_html=True)
    st.markdown("")
    if st.button("Upload Resume" if not done1 else "Change Resume", key="go1"):
        st.switch_page("pages/1_Upload_Resume.py")

with c2:
    done2 = bool(st.session_state.analysis_result)
    st.markdown(f"""
    <div class="step-card">
        <div class="num">{'✅' if done2 else '💼'}</div>
        <h3>Step 2 — Paste Job Description</h3>
        <p>Paste any job description. We analyse the role and match it to your resume instantly.</p>
    </div>""", unsafe_allow_html=True)
    st.markdown("")
    if st.button("Paste Job Description", key="go2", disabled=not done1):
        st.switch_page("pages/2_Job_Description.py")
    if not done1:
        st.caption("⚠️ Upload resume first")

with c3:
    st.markdown(f"""
    <div class="step-card">
        <div class="num">{'✅' if done2 else '📊'}</div>
        <h3>Step 3 — Results & Interview</h3>
        <p>See your match score, skill gaps, employability prediction and practice with AI interview.</p>
    </div>""", unsafe_allow_html=True)
    st.markdown("")
    if st.button("View Results & Interview", key="go3", disabled=not done2):
        st.switch_page("pages/3_Results.py")
    if not done2:
        st.caption("⚠️ Complete Steps 1 & 2 first")

st.markdown("---")
st.markdown('<div style="text-align:center;color:#444;font-size:0.8rem">🔒 Resume processed locally · Never stored permanently · Powered by NVIDIA AI</div>', unsafe_allow_html=True)
