import streamlit as st
from utils.resume_parser import parse_resume

st.set_page_config(page_title="Upload Resume", page_icon="📄", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Space Grotesk', sans-serif; }
    .stApp { background: #0a0a0f; color: #e8e8f0; }
    .page-header { padding: 2rem 0 1rem; border-bottom: 1px solid #2a2a3a; margin-bottom: 2rem; }
    .page-header h1 { color: #a78bfa; font-size: 2rem; font-weight: 700; }
    .page-header p { color: #9090b0; margin-top: 0.3rem; }
    .tip-card { background: #12121a; border: 1px solid #2a2a3a; border-radius: 12px; padding: 1.25rem; }
    .tip-card h4 { color: #a78bfa; margin-bottom: 0.5rem; }
    .tip-card li { color: #9090b0; font-size: 0.88rem; line-height: 1.8; }
    .success-box { background: rgba(34,197,94,0.08); border: 1px solid #22c55e;
        border-radius: 12px; padding: 1.25rem; margin: 1rem 0; }
    div[data-testid="stButton"] button { background: linear-gradient(135deg, #7c3aed, #9b59b6);
        color: white; border: none; border-radius: 10px; padding: 0.75rem 2rem;
        font-weight: 600; width: 100%; transition: all 0.3s ease; }
    div[data-testid="stButton"] button:hover { transform: translateY(-2px); }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="page-header">
    <h1>📄 Step 1 — Upload Your Resume</h1>
    <p>We'll extract your skills, experience, and profile automatically</p>
</div>""", unsafe_allow_html=True)

if st.button("← Back"):
    st.switch_page("app.py")

col1, col2 = st.columns([3, 2])

with col1:
    if st.session_state.get("resume_name"):
        st.markdown(f"""
        <div class="success-box">
            ✅ <strong>Resume loaded:</strong> {st.session_state.resume_name}
            <br><span style="color:#9090b0;font-size:0.88rem">Upload a new file to replace it</span>
        </div>""", unsafe_allow_html=True)

    uploaded = st.file_uploader("Upload your resume", type=["pdf", "txt", "docx"],
                                 help="PDF works best. Max 10MB.")
    if uploaded:
        with st.spinner("Extracting resume content..."):
            try:
                text = parse_resume(uploaded)
                if text and len(text.strip()) > 50:
                    st.session_state.resume_text = text
                    st.session_state.resume_name = uploaded.name
                    st.session_state.analysis_result = None  # reset analysis
                    st.success(f"✅ **{uploaded.name}** ready! ({len(text.split())} words)")
                else:
                    st.error("Could not extract text. Try a different file or paste below.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    st.markdown("#### Or paste resume text")
    pasted = st.text_area("", height=180, placeholder="Paste your resume content here...", key="paste")
    if st.button("Use Pasted Text"):
        if pasted and len(pasted.strip()) > 50:
            st.session_state.resume_text = pasted
            st.session_state.resume_name = "Pasted Resume"
            st.session_state.analysis_result = None
            st.success("✅ Resume text saved!")
            st.rerun()
        else:
            st.warning("Please paste at least 50 characters.")

with col2:
    st.markdown("""
    <div class="tip-card">
        <h4>💡 Tips for best results</h4>
        <ul>
            <li>Use a text-based PDF (not scanned)</li>
            <li>Include your skills section clearly</li>
            <li>List technologies and tools explicitly</li>
            <li>Include work experience with dates</li>
        </ul>
    </div>""", unsafe_allow_html=True)

st.markdown("---")
col_a, col_b = st.columns(2)
with col_a:
    if st.session_state.get("resume_text") and st.button("🗑️ Clear Resume"):
        st.session_state.resume_text = None
        st.session_state.resume_name = None
        st.session_state.analysis_result = None
        st.rerun()
with col_b:
    if st.session_state.get("resume_text"):
        if st.button("Next → Paste Job Description"):
            st.switch_page("pages/2_Job_Description.py")
