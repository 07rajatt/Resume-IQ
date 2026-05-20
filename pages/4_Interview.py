import streamlit as st
from utils.ai_interviewer import AIInterviewer

st.set_page_config(page_title="Interview", page_icon="🎤", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Space Grotesk', sans-serif; }
    .stApp { background: #0a0a0f; color: #e8e8f0; }
    .prog-bg { background: #1e1e2e; border-radius: 50px; height: 7px; margin: 4px 0 12px; }
    .prog-fill { height: 100%; border-radius: 50px; background: linear-gradient(90deg, #7c3aed, #a78bfa); }
    .bubble-ai { background: #12121a; border: 1px solid #2a2a3a; border-radius: 12px;
        border-top-left-radius: 3px; padding: 1rem 1.25rem; margin: 0.5rem 0; line-height: 1.7; }
    .bubble-user { background: rgba(34,197,94,0.08); border: 1px solid rgba(34,197,94,0.2);
        border-radius: 12px; border-top-right-radius: 3px;
        padding: 1rem 1.25rem; margin: 0.5rem 0; line-height: 1.7; }
    .feedback-card { border-radius: 12px; padding: 1.25rem; margin: 0.5rem 0; border-left: 4px solid; }
    .score-badge { display: inline-block; padding: 0.25rem 0.7rem; border-radius: 20px;
        font-weight: 700; font-size: 0.85rem; margin-bottom: 0.5rem; }
    .summary-card { background: rgba(124,58,237,0.1); border: 2px solid #7c3aed;
        border-radius: 16px; padding: 2rem; text-align: center; }
    .stat-box { background: #12121a; border: 1px solid #2a2a3a; border-radius: 12px;
        padding: 1rem; text-align: center; }
    .stat-box .val { font-size: 1.8rem; font-weight: 700; color: #a78bfa; }
    .stat-box .lbl { font-size: 0.78rem; color: #9090b0; }
    div[data-testid="stButton"] button { background: linear-gradient(135deg, #7c3aed, #9b59b6);
        color: white; border: none; border-radius: 10px; padding: 0.75rem 2rem;
        font-weight: 600; width: 100%; }
    div[data-testid="stButton"] button:hover { transform: translateY(-2px); }
</style>
""", unsafe_allow_html=True)

# ── Guards ────────────────────────────────────────────────────────────────────
if not st.session_state.get("resume_text"):
    st.error("No resume found.")
    if st.button("← Home"): st.switch_page("app.py")
    st.stop()

# ── Session Init ──────────────────────────────────────────────────────────────
for key, val in [("messages", []), ("scores", []), ("interview_active", False),
                 ("interview_done", False), ("questions_answered", 0),
                 ("current_question_num", 0), ("awaiting_answer", False)]:
    if key not in st.session_state:
        st.session_state[key] = val

num_q      = st.session_state.get("num_questions", 5)
itype      = st.session_state.get("interview_type", "Mixed")
difficulty = st.session_state.get("difficulty", "Intermediate")

# ── Header ────────────────────────────────────────────────────────────────────
col_back, col_info, col_end = st.columns([1, 5, 1])
with col_back:
    if st.button("← Results"):
        st.switch_page("pages/3_Results.py")
with col_info:
    answered = st.session_state.questions_answered
    st.markdown(f"## 🎤 {itype} Interview — {difficulty}")
    st.markdown(f'<div style="color:#9090b0;font-size:0.85rem">{answered}/{num_q} questions answered</div>', unsafe_allow_html=True)
    pct = int(answered / num_q * 100) if num_q > 0 else 0
    st.markdown(f'<div class="prog-bg"><div class="prog-fill" style="width:{pct}%"></div></div>', unsafe_allow_html=True)
with col_end:
    if st.session_state.interview_active:
        if st.button("🛑 End"):
            st.session_state.interview_done = True
            st.session_state.interview_active = False
            st.rerun()

st.markdown("---")

# ── Interview Done: Summary ───────────────────────────────────────────────────
if st.session_state.interview_done and st.session_state.scores:
    scores = st.session_state.scores
    avg = sum(scores) / len(scores)
    if avg >= 8:   grade, emoji = "Excellent", "🌟"
    elif avg >= 6: grade, emoji = "Good",      "👍"
    elif avg >= 4: grade, emoji = "Fair",      "📈"
    else:          grade, emoji = "Needs Work","💪"

    st.markdown(f"""
    <div class="summary-card">
        <div style="font-size:3rem">{emoji}</div>
        <h2 style="color:#a78bfa">Interview Complete!</h2>
    </div>""", unsafe_allow_html=True)
    st.markdown("")

    c1, c2, c3 = st.columns(3)
    with c1: st.markdown(f'<div class="stat-box"><div class="val">{avg:.1f}/10</div><div class="lbl">Average Score</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="stat-box"><div class="val">{len(scores)}</div><div class="lbl">Questions Answered</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="stat-box"><div class="val">{grade}</div><div class="lbl">Overall Grade</div></div>', unsafe_allow_html=True)

    st.markdown("")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔄 Try Again"):
            for k in ["messages","scores","questions_answered","current_question_num",
                      "interview_active","interview_done","awaiting_answer"]:
                st.session_state[k] = [] if k in ["messages","scores"] else (False if "active" in k or "done" in k or "awaiting" in k else 0)
            st.rerun()
    with c2:
        if st.button("📊 Back to Results"):
            st.switch_page("pages/3_Results.py")

    st.markdown("---")
    st.markdown("### 📜 Transcript")

# ── Chat Display ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    role     = msg["role"]
    content  = msg["content"]
    msg_type = msg.get("type", "text")

    if role == "assistant":
        if msg_type == "feedback":
            score = msg.get("score", 5)
            if score >= 8:   fb_bg, fb_border, score_bg = "#0a1f0a", "#22c55e", "rgba(34,197,94,0.2)"
            elif score >= 6: fb_bg, fb_border, score_bg = "#0a0f1f", "#3b82f6", "rgba(59,130,246,0.2)"
            elif score >= 4: fb_bg, fb_border, score_bg = "#1f1a0a", "#f59e0b", "rgba(245,158,11,0.2)"
            else:            fb_bg, fb_border, score_bg = "#1f0a0a", "#ef4444", "rgba(239,68,68,0.2)"
            st.markdown(f"""
            <div class="feedback-card" style="background:{fb_bg};border-left-color:{fb_border}">
                <span class="score-badge" style="background:{score_bg};color:{fb_border}">Score: {score}/10</span>
                <div style="color:#c4b5fd;line-height:1.7">{content}</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bubble-ai">🤖 {content}</div>', unsafe_allow_html=True)
    else:
        if content != "[Skipped]":
            st.markdown(f'<div class="bubble-user">👤 {content}</div>', unsafe_allow_html=True)

# ── Start Screen ──────────────────────────────────────────────────────────────
if not st.session_state.interview_active and not st.session_state.interview_done:
    if not st.session_state.messages:
        st.markdown(f"""
        <div style="text-align:center;padding:2.5rem 0">
            <div style="font-size:3.5rem">🎤</div>
            <h3 style="color:#a78bfa">Ready for your {itype} interview?</h3>
            <p style="color:#9090b0">{num_q} questions · {difficulty} difficulty · Tailored to your resume & job</p>
        </div>""", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        if st.button("🚀 Start Interview"):
            st.session_state.interview_active = True
            for k in ["messages","scores","questions_answered","current_question_num","awaiting_answer"]:
                st.session_state[k] = [] if k in ["messages","scores"] else (False if k == "awaiting_answer" else 0)
            st.rerun()

# ── Active Interview ──────────────────────────────────────────────────────────
if st.session_state.interview_active and not st.session_state.interview_done:
    interviewer = AIInterviewer(
        resume_text=st.session_state.resume_text,
        interview_type=itype,
        difficulty=difficulty,
        num_questions=num_q,
        follow_up=True
    )

    if not st.session_state.messages:
        with st.spinner("Preparing first question..."):
            intro, first_q = interviewer.start_interview()
        st.session_state.messages += [
            {"role": "assistant", "content": intro, "type": "intro"},
            {"role": "assistant", "content": first_q, "type": "question"}
        ]
        st.session_state.current_question_num = 1
        st.session_state.awaiting_answer = True
        st.rerun()

    if st.session_state.awaiting_answer and st.session_state.questions_answered < num_q:
        st.markdown("---")
        with st.form("answer_form", clear_on_submit=True):
            answer = st.text_area("Your Answer", height=130,
                placeholder="Type your answer here... Be specific and use examples from your experience.",
                label_visibility="collapsed")
            c1, c2 = st.columns([3, 1])
            with c1: submitted = st.form_submit_button("📤 Submit Answer", use_container_width=True)
            with c2: skipped   = st.form_submit_button("⏭️ Skip", use_container_width=True)

        if submitted and answer.strip():
            st.session_state.messages.append({"role": "user", "content": answer})
            st.session_state.questions_answered += 1
            st.session_state.awaiting_answer = False
            with st.spinner("Evaluating your answer..."):
                last_q = next((m["content"] for m in reversed(st.session_state.messages)
                               if m.get("type") == "question"), "")
                feedback, score = interviewer.evaluate_answer(last_q, answer)
            st.session_state.scores.append(score)
            st.session_state.messages.append({"role": "assistant", "content": feedback, "type": "feedback", "score": score})

            if st.session_state.questions_answered < num_q:
                with st.spinner("Loading next question..."):
                    next_q = interviewer.get_next_question(st.session_state.messages,
                                                           st.session_state.current_question_num + 1)
                st.session_state.messages.append({"role": "assistant", "content": next_q, "type": "question"})
                st.session_state.current_question_num += 1
                st.session_state.awaiting_answer = True
            else:
                st.session_state.interview_done = True
                st.session_state.interview_active = False
            st.rerun()

        elif skipped:
            st.session_state.messages.append({"role": "user", "content": "[Skipped]"})
            st.session_state.questions_answered += 1
            st.session_state.awaiting_answer = False
            if st.session_state.questions_answered < num_q:
                with st.spinner("Loading next question..."):
                    next_q = interviewer.get_next_question(st.session_state.messages,
                                                           st.session_state.current_question_num + 1)
                st.session_state.messages.append({"role": "assistant", "content": next_q, "type": "question"})
                st.session_state.current_question_num += 1
                st.session_state.awaiting_answer = True
            else:
                st.session_state.interview_done = True
                st.session_state.interview_active = False
            st.rerun()
