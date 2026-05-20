import streamlit as st

st.set_page_config(page_title="Results", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Space Grotesk', sans-serif; }
    .stApp { background: #0a0a0f; color: #e8e8f0; }

    .page-header { padding: 2rem 0 1rem; border-bottom: 1px solid #2a2a3a; margin-bottom: 1.5rem; }
    .page-header h1 { color: #a78bfa; font-size: 2rem; font-weight: 700; }

    .score-hero { border-radius: 20px; padding: 2rem; text-align: center; margin-bottom: 1.5rem; }
    .score-hero .pct { font-size: 4.5rem; font-weight: 700; line-height: 1; }
    .score-hero .grade { font-size: 1.3rem; font-weight: 600; margin-top: 0.4rem; }
    .score-hero .sub { color: #9090b0; font-size: 0.85rem; margin-top: 0.3rem; }

    .card { background: #12121a; border: 1px solid #2a2a3a; border-radius: 14px; padding: 1.25rem; margin: 0.5rem 0; }
    .card h4 { color: #a78bfa; font-size: 1rem; margin-bottom: 0.75rem; }

    .metric { text-align: center; }
    .metric .val { font-size: 1.6rem; font-weight: 700; }
    .metric .lbl { font-size: 0.78rem; color: #9090b0; margin-top: 0.2rem; }

    .bar-bg { background: #1e1e2e; border-radius: 50px; height: 9px; margin: 3px 0 10px; }
    .bar-fill { height: 100%; border-radius: 50px; }

    .skill-tag { display: inline-block; border-radius: 20px;
        padding: 0.18rem 0.65rem; margin: 0.18rem; font-size: 0.8rem; }
    .matched  { background: rgba(34,197,94,0.12);  border: 1px solid #22c55e; color: #86efac; }
    .missing  { background: rgba(239,68,68,0.12);  border: 1px solid #ef4444; color: #fca5a5; }
    .neutral  { background: rgba(124,58,237,0.12); border: 1px solid #7c3aed; color: #c4b5fd; }
    .pref     { background: rgba(59,130,246,0.12); border: 1px solid #3b82f6; color: #93c5fd; }

    .tip-item { background: #12121a; border-left: 3px solid #7c3aed; border-radius: 0 8px 8px 0;
        padding: 0.6rem 1rem; margin: 0.35rem 0; font-size: 0.88rem; color: #c4b5fd; }

    .employ-card { border-radius: 14px; padding: 1.5rem; text-align: center; }
    .employ-card .prob { font-size: 3rem; font-weight: 700; }
    .employ-card .label { font-size: 1.1rem; font-weight: 600; margin-top: 0.3rem; }
    .employ-card .source { font-size: 0.78rem; color: #9090b0; margin-top: 0.3rem; }

    div[data-testid="stButton"] button { background: linear-gradient(135deg, #7c3aed, #9b59b6);
        color: white; border: none; border-radius: 10px; padding: 0.75rem 2rem;
        font-weight: 600; width: 100%; transition: all 0.3s ease; }
    div[data-testid="stButton"] button:hover { transform: translateY(-2px); }
</style>
""", unsafe_allow_html=True)

# ── Guard ─────────────────────────────────────────────────────────────────────
if not st.session_state.get("analysis_result"):
    st.error("⚠️ No analysis found. Please complete Steps 1 and 2 first.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    st.stop()

r = st.session_state.analysis_result

st.markdown("""
<div class="page-header">
    <h1>📊 Your Results</h1>
</div>""", unsafe_allow_html=True)

col_back, col_redo, _ = st.columns([1, 1, 4])
with col_back:
    if st.button("← Home"):
        st.switch_page("app.py")
with col_redo:
    if st.button("🔄 New Job"):
        st.session_state.analysis_result = None
        st.switch_page("pages/2_Job_Description.py")

st.markdown("---")

# ════════════════════════════════════════════════════════════════
# ROW 1: Match Score + Employability side by side
# ════════════════════════════════════════════════════════════════
col_match, col_employ = st.columns(2)

with col_match:
    color = r["match"]["grade_color"]
    st.markdown(f"""
    <div class="score-hero" style="background:rgba(0,0,0,0.3);border:2px solid {color}">
        <div class="pct" style="color:{color}">{r['match']['composite_pct']}%</div>
        <div class="grade" style="color:{color}">{r['match']['grade']}</div>
        <div class="sub">Resume ↔ Job Description Match</div>
    </div>""", unsafe_allow_html=True)

    # 3 sub-scores
    c1, c2, c3 = st.columns(3)
    scores = [
        ("Semantic\nSimilarity", r["match"]["cosine_pct"], "#a78bfa"),
        ("Skill\nOverlap", r["match"]["skill_pct"], "#3b82f6"),
        ("Experience\nAlign", r["match"]["experience_pct"], "#22c55e"),
    ]
    for col, (label, val, clr) in zip([c1, c2, c3], scores):
        with col:
            st.markdown(f'<div class="metric"><div class="val" style="color:{clr}">{val}%</div><div class="lbl">{label}</div></div>', unsafe_allow_html=True)

    # Score bars
    st.markdown("")
    for label, val, clr in scores:
        lbl = label.replace("\n", " ")
        st.markdown(f"""
        <div style="margin:4px 0">
            <div style="display:flex;justify-content:space-between;font-size:0.8rem;color:#9090b0;margin-bottom:2px">
                <span>{lbl}</span><span>{val}%</span>
            </div>
            <div class="bar-bg"><div class="bar-fill" style="width:{val}%;background:{clr}"></div></div>
        </div>""", unsafe_allow_html=True)

with col_employ:
    e = r["employability"]
    st.markdown(f"""
    <div class="employ-card" style="background:rgba(0,0,0,0.3);border:2px solid {e['color']};height:100%">
        <div class="prob" style="color:{e['color']}">{e['probability']}%</div>
        <div class="label" style="color:{e['color']}">{e['label']}</div>
        <div class="source">Employability Score · {e['source']}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("---")

# ════════════════════════════════════════════════════════════════
# ROW 2: Skill Gap + Candidate Profile
# ════════════════════════════════════════════════════════════════
col_gap, col_profile = st.columns(2)

with col_gap:
    sg = r["skill_gap"]
    st.markdown('<div class="card"><h4>🎯 Skill Gap Analysis</h4>', unsafe_allow_html=True)

    st.markdown(f"**✅ Required Skills Matched ({sg['req_match_pct']}%)**")
    if sg["matched"]:
        st.markdown("".join(f'<span class="skill-tag matched">✓ {s}</span>' for s in sg["matched"]), unsafe_allow_html=True)
    else:
        st.caption("None matched")

    st.markdown("**❌ Required Skills Missing**")
    if sg["missing"]:
        st.markdown("".join(f'<span class="skill-tag missing">✗ {s}</span>' for s in sg["missing"]), unsafe_allow_html=True)
    else:
        st.markdown('<span style="color:#22c55e;font-size:0.9rem">🎉 All required skills matched!</span>', unsafe_allow_html=True)

    if sg["preferred_matched"]:
        st.markdown("**🔵 Preferred Skills Matched**")
        st.markdown("".join(f'<span class="skill-tag pref">+ {s}</span>' for s in sg["preferred_matched"]), unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Job Summary
    j = r["job"]
    st.markdown(f"""
    <div class="card" style="margin-top:0.5rem">
        <h4>💼 Job Summary</h4>
        <div style="color:#c4b5fd;font-size:0.9rem;line-height:2">
            📂 <strong>Role:</strong> {j['role']}<br>
            🎚️ <strong>Level:</strong> {j['level']}<br>
            🎓 <strong>Education:</strong> {j['education_req']}<br>
            🛠️ <strong>Required Skills:</strong> {', '.join(j['required_skills']) or 'Not specified'}
        </div>
    </div>""", unsafe_allow_html=True)

with col_profile:
    c = r["candidate"]
    st.markdown('<div class="card"><h4>👤 Your Profile (from Resume)</h4>', unsafe_allow_html=True)

    st.markdown(f"**🛠️ Skills Detected ({c['skills_count']} total)**")
    if c["skills"]:
        for cat, skills in c["skills_by_cat"].items():
            st.markdown("".join(f'<span class="skill-tag neutral">{s}</span>' for s in skills), unsafe_allow_html=True)
    else:
        st.caption("No skills detected — check your resume format")

    if c["education"]:
        st.markdown("**🎓 Education**")
        for edu in c["education"][:2]:
            st.markdown(f'<div style="color:#c4b5fd;font-size:0.88rem">• {edu}</div>', unsafe_allow_html=True)

    exp = c["experience"]
    st.markdown("**💼 Experience**")
    st.markdown(f"""
    <div style="color:#c4b5fd;font-size:0.88rem;line-height:2">
        {'• Has internship experience ✓' if exp.get('has_internship') else '• No internship detected'}<br>
        {f"• {exp['years_of_experience']} years of experience" if exp.get('years_of_experience') else '• Years not explicitly mentioned'}
    </div>""", unsafe_allow_html=True)

    if c["certifications"]:
        st.markdown("**🏆 Certifications**")
        for cert in c["certifications"][:2]:
            st.markdown(f'<div style="color:#c4b5fd;font-size:0.88rem">• {cert[:80]}...</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")

# ════════════════════════════════════════════════════════════════
# ROW 3: Tips + Interview CTA
# ════════════════════════════════════════════════════════════════
col_tips, col_cta = st.columns([3, 2])

with col_tips:
    st.markdown("### 💡 Improvement Tips")
    for tip in r["tips"]:
        st.markdown(f'<div class="tip-item">{tip}</div>', unsafe_allow_html=True)

with col_cta:
    st.markdown("### 🎤 Practice Interview")
    st.markdown("""
    <div class="card" style="text-align:center">
        <div style="font-size:2.5rem">🎤</div>
        <div style="color:#e8e8f0;font-weight:600;margin:0.5rem 0">Ready to practice?</div>
        <div style="color:#9090b0;font-size:0.88rem">
            Start a mock interview with AI-generated questions tailored to this job and your resume.
        </div>
    </div>""", unsafe_allow_html=True)

    st.markdown("")
    itype = st.selectbox("Interview type", ["Mixed", "Technical", "HR", "General"])
    difficulty = st.select_slider("Difficulty", ["Beginner", "Intermediate", "Advanced", "Expert"],
                                   value="Intermediate")
    num_q = st.slider("Number of questions", 3, 10, 5)

    if st.button("🚀 Start Mock Interview"):
        st.session_state.interview_type = itype
        st.session_state.difficulty = difficulty
        st.session_state.num_questions = num_q
        st.session_state.messages = []
        st.session_state.scores = []
        st.session_state.questions_answered = 0
        st.session_state.interview_active = False
        st.session_state.interview_done = False
        st.switch_page("pages/4_Interview.py")
