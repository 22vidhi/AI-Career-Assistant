import streamlit as st
import os
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime
from collections import Counter

from modules.resume_parser import parse_resume
from modules.scorer import (
    calculate_weighted_score, extract_skills_semantic,
    ALL_KNOWN_SKILLS, get_course_for_skill,
)
from modules.resume_optimizer import optimize_resume
from modules.job_fetcher import fetch_jobs
from modules.personalization import (
    log_activity, get_preferred_skills,
    personalization_boost, get_disliked_skills, get_interaction_stats,
)
from modules.career_coach import (
    update_skill_gap_db, get_top_skill_gaps, get_all_skill_demand,
    generate_career_advice, get_unread_notifications, mark_notifications_read,
)
from database import SessionLocal, Job as DBJob, UserProfile, init_db

init_db()

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Career Assistant",
    page_icon="rocket",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Reset & Base ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

/* ── Background ── */
[data-testid="stAppViewContainer"] {
    background: #060b18;
    background-image:
        radial-gradient(ellipse 80% 60% at 50% -10%, rgba(59,130,246,0.15) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 100%, rgba(139,92,246,0.08) 0%, transparent 50%);
}
[data-testid="stHeader"] { background: transparent !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #080d1a 0%, #0d1424 100%) !important;
    border-right: 1px solid rgba(59,130,246,0.15) !important;
}
[data-testid="stSidebar"] * { color: #94a3b8 !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .stButton > button {
    background: rgba(59,130,246,0.15) !important;
    border: 1px solid rgba(59,130,246,0.3) !important;
    color: #60a5fa !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] { gap: 0; }
[data-testid="stTabs"] [role="tablist"] {
    border-bottom: 1px solid rgba(59,130,246,0.15);
    gap: 4px;
    padding-bottom: 0;
}
[data-testid="stTabs"] button {
    color: #64748b !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
    border-radius: 8px 8px 0 0 !important;
    padding: 8px 16px !important;
    background: transparent !important;
    border: none !important;
    transition: all 0.2s !important;
}
[data-testid="stTabs"] button:hover { color: #94a3b8 !important; background: rgba(255,255,255,0.04) !important; }
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #60a5fa !important;
    background: rgba(59,130,246,0.1) !important;
    border-bottom: 2px solid #3b82f6 !important;
}

/* ── Inputs ── */
[data-testid="stTextInput"] > div > div > input {
    background: #0f1929 !important;
    border: 1px solid rgba(59,130,246,0.25) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
    padding: 8px 12px !important;
}
[data-testid="stTextInput"] > div > div > input:focus {
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 2px rgba(59,130,246,0.2) !important;
}
[data-testid="stFileUploader"] {
    background: rgba(15,25,41,0.5) !important;
    border: 2px dashed rgba(59,130,246,0.3) !important;
    border-radius: 12px !important;
    transition: border-color 0.2s !important;
}
[data-testid="stFileUploader"]:hover { border-color: rgba(59,130,246,0.6) !important; }
[data-testid="stSelectbox"] > div > div {
    background: #0f1929 !important;
    border: 1px solid rgba(59,130,246,0.25) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}

/* ── Sliders ── */
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
    background: #3b82f6 !important;
    border-color: #3b82f6 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1e3a8a 0%, #1d4ed8 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    height: 2.8em !important;
    width: 100% !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 2px 12px rgba(59,130,246,0.3) !important;
    letter-spacing: 0.01em !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(59,130,246,0.4) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #0f1929 0%, #080d1a 100%) !important;
    border: 1px solid rgba(59,130,246,0.2) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
[data-testid="stMetric"]:hover {
    border-color: rgba(59,130,246,0.5) !important;
    box-shadow: 0 4px 16px rgba(59,130,246,0.12) !important;
}
[data-testid="stMetricValue"] { color: #60a5fa !important; font-size: 1.9rem !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #64748b !important; font-size: 0.82rem !important; }

/* ── Expanders ── */
[data-testid="stExpander"] {
    background: #0b1220 !important;
    border: 1px solid rgba(59,130,246,0.15) !important;
    border-radius: 10px !important;
    margin-bottom: 8px !important;
    overflow: hidden !important;
    transition: border-color 0.2s !important;
}
[data-testid="stExpander"]:hover { border-color: rgba(59,130,246,0.35) !important; }
[data-testid="stExpander"] summary {
    color: #e2e8f0 !important;
    font-weight: 500 !important;
    padding: 12px 16px !important;
    cursor: pointer !important;
}

/* ── Alerts ── */
[data-testid="stAlert"] { border-radius: 10px !important; }

/* ── Dividers ── */
hr { border-color: rgba(59,130,246,0.12) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #060b18; }
::-webkit-scrollbar-thumb { background: #1e3a8a; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #2563eb; }

/* ─────────── Custom Components ─────────── */

/* Job card */
@keyframes slideUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}
.job-card {
    background: linear-gradient(135deg, #0f1929 0%, #080d1a 100%);
    border: 1px solid rgba(59,130,246,0.18);
    border-radius: 16px;
    padding: 20px 22px;
    margin-bottom: 14px;
    position: relative;
    overflow: hidden;
    animation: slideUp 0.4s ease forwards;
    transition: border-color 0.3s, box-shadow 0.3s, transform 0.2s;
}
.job-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #3b82f6, #8b5cf6, #3b82f6);
    background-size: 200% 100%;
    animation: shimmer 3s linear infinite;
}
@keyframes shimmer {
    0%   { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}
.job-card:hover {
    border-color: rgba(59,130,246,0.5);
    box-shadow: 0 8px 32px rgba(59,130,246,0.15);
    transform: translateY(-2px);
}

/* Score ring */
.score-ring {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 80px; height: 80px;
    border-radius: 50%;
    font-size: 1.25rem;
    font-weight: 800;
    border: 3px solid;
    flex-shrink: 0;
    position: relative;
    background: rgba(0,0,0,0.3);
    animation: popIn 0.5s cubic-bezier(0.34,1.56,0.64,1) forwards;
}
@keyframes popIn {
    from { transform: scale(0.5); opacity: 0; }
    to   { transform: scale(1); opacity: 1; }
}

/* Score mini-bar */
.sbar { margin: 5px 0; }
.sbar-label { font-size: 0.75rem; color: #64748b; margin-bottom: 3px; display: flex; justify-content: space-between; }
.sbar-track { background: rgba(255,255,255,0.06); border-radius: 4px; height: 5px; overflow: hidden; }
.sbar-fill  { height: 5px; border-radius: 4px; transition: width 1s cubic-bezier(0.4,0,0.2,1); }

/* Skill tags */
@keyframes tagIn {
    from { opacity:0; transform: scale(0.8); }
    to   { opacity:1; transform: scale(1); }
}
.stag {
    display: inline-block;
    padding: 3px 11px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
    margin: 2px 2px;
    background: rgba(59,130,246,0.1);
    border: 1px solid rgba(59,130,246,0.35);
    color: #93c5fd;
    animation: tagIn 0.3s ease forwards;
    transition: background 0.2s, border-color 0.2s;
}
.stag:hover { background: rgba(59,130,246,0.22); border-color: #3b82f6; }
.stag.miss {
    background: rgba(245,158,11,0.1);
    border-color: rgba(245,158,11,0.35);
    color: #fcd34d;
}

/* Apply button */
.apply-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: linear-gradient(135deg, #1d4ed8, #7c3aed);
    color: #fff !important;
    text-decoration: none !important;
    padding: 8px 18px;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.85rem;
    transition: opacity 0.2s, transform 0.2s;
    box-shadow: 0 2px 12px rgba(59,130,246,0.25);
}
.apply-btn:hover { opacity: 0.9; transform: translateY(-1px); }

/* Section headers */
.sec-hdr {
    font-size: 1.25rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 20px 0 12px;
    display: flex;
    align-items: center;
    gap: 10px;
}
.sec-hdr::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(59,130,246,0.4), transparent);
}

/* Notification dot */
@keyframes pulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(239,68,68,0.5); }
    50%       { box-shadow: 0 0 0 6px rgba(239,68,68,0); }
}
.notif-dot {
    display: inline-block;
    width: 8px; height: 8px;
    background: #ef4444;
    border-radius: 50%;
    margin-left: 6px;
    animation: pulse 2s infinite;
}

/* Coach card */
.coach-card {
    background: #0b1220;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 10px;
    border-left: 3px solid;
    display: flex;
    align-items: flex-start;
    gap: 12px;
    animation: slideUp 0.35s ease forwards;
    transition: transform 0.2s;
}
.coach-card:hover { transform: translateX(4px); }
.coach-icon { font-size: 1.5rem; flex-shrink: 0; margin-top: 1px; }
.coach-text { color: #cbd5e1; font-size: 0.9rem; line-height: 1.5; }
.coach-link { color: #60a5fa; font-size: 0.82rem; text-decoration: none; margin-top: 4px; display: block; }
.coach-link:hover { color: #93c5fd; }

/* Hero banner */
@keyframes hue-rotate {
    0%   { filter: hue-rotate(0deg); }
    100% { filter: hue-rotate(360deg); }
}
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
}
.hero h1 {
    font-size: 2.6rem;
    font-weight: 800;
    background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #60a5fa 100%);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: shimmer 4s linear infinite;
    margin: 0;
    letter-spacing: -1px;
}
.hero p { color: #64748b; margin: 6px 0 0; font-size: 1rem; }

/* Empty state */
.empty-state {
    text-align: center;
    padding: 4rem 2rem;
    background: rgba(15,25,41,0.4);
    border: 2px dashed rgba(59,130,246,0.2);
    border-radius: 20px;
    margin-top: 2rem;
}
.empty-state .big-icon { font-size: 3.5rem; margin-bottom: 1rem; }
.empty-state h3 { color: #475569; margin: 0 0 0.5rem; font-size: 1.2rem; }
.empty-state p  { color: #334155; margin: 0; font-size: 0.9rem; }

/* manage job row */
.job-row {
    background: #0b1220;
    border: 1px solid rgba(59,130,246,0.15);
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    animation: slideUp 0.3s ease forwards;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.job-row:hover {
    border-color: rgba(59,130,246,0.4);
    box-shadow: 0 4px 16px rgba(59,130,246,0.08);
}
.job-row-title { color: #e2e8f0; font-weight: 600; font-size: 0.95rem; }
.job-row-sub   { color: #64748b; font-size: 0.8rem; margin-top: 2px; }
.status-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    white-space: nowrap;
}
</style>
""", unsafe_allow_html=True)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def score_color(s):
    return "#10b981" if s >= 75 else "#f59e0b" if s >= 50 else "#ef4444"

def score_label(s):
    return "Strong Match" if s >= 75 else "Good Match" if s >= 50 else "Weak Match"

def tag_html(skills, miss=False):
    cls = "stag miss" if miss else "stag"
    return "".join(f'<span class="{cls}">{s}</span>' for s in skills)

def sbar(label, val, color="#3b82f6"):
    pct = min(100, max(0, val))
    return f"""<div class="sbar">
        <div class="sbar-label"><span>{label}</span><span style="color:{color};font-weight:600;">{pct:.0f}%</span></div>
        <div class="sbar-track"><div class="sbar-fill" style="width:{pct}%;background:{color};"></div></div>
    </div>"""

def status_badge(status):
    colors = {
        "saved":      ("#10b981","rgba(16,185,129,0.15)"),
        "auto_saved": ("#3b82f6","rgba(59,130,246,0.15)"),
        "found":      ("#64748b","rgba(100,116,139,0.15)"),
        "ignored":    ("#ef4444","rgba(239,68,68,0.15)"),
    }
    c, bg = colors.get(status, ("#64748b","rgba(100,116,139,0.15)"))
    label = status.replace("_"," ").title()
    return f'<span class="status-badge" style="color:{c};background:{bg};border:1px solid {c}40;">{label}</span>'


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## AI Career Assistant")
    st.markdown("---")
    st.markdown("### Your Profile")
    uploaded_file      = st.file_uploader("Resume (DOCX / PDF)", type=["docx","pdf"])
    job_search_query   = st.text_input("Target Role", "Data Scientist")
    preferred_location = st.text_input("Location", "Remote")
    experience_years   = st.slider("Years of Experience", 0, 20, 2)

    st.markdown("---")
    st.markdown("### Agent Intelligence")
    
    _db = SessionLocal()
    try:
        prof = _db.query(UserProfile).first()
        
        # Action button to trigger the agent
        if st.button("🚀 Run AI Agent Now"):
            with st.spinner("AI Agent is analyzing market trends..."):
                from agent import run_agent_sync
                run_agent_sync(_db)
                st.success("Agent run complete!")
                st.rerun()

        # Display status
        if prof and prof.agent_last_run:
            diff = datetime.utcnow() - prof.agent_last_run
            secs = diff.total_seconds()
            if secs < 60:
                st.markdown(f'<div style="background:rgba(16,185,129,0.1);padding:10px;border-radius:8px;border-left:4px solid #10b981;color:#10b981;font-size:0.85rem;"><b>Status:</b> Just now</div>', unsafe_allow_html=True)
            elif secs < 3600:
                st.markdown(f'<div style="background:rgba(59,130,246,0.1);padding:10px;border-radius:8px;border-left:4px solid #3b82f6;color:#3b82f6;font-size:0.85rem;"><b>Status:</b> {int(secs/60)}m ago</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="background:rgba(245,158,11,0.1);padding:10px;border-radius:8px;border-left:4px solid #f59e0b;color:#f59e0b;font-size:0.85rem;"><b>Status:</b> {int(secs/3600)}h ago</div>', unsafe_allow_html=True)
        else:
            st.info("Agent hasn't run yet.")
    finally:
        _db.close()

    notifs = get_unread_notifications(5)
    if notifs:
        st.markdown("---")
        st.markdown(f"### Notifications ({len(notifs)})")
        for n in notifs:
            icon = {"high_match":"🔥","course_suggest":"📚","query_change":"🔄","low_score":"⚠️"}.get(n.notif_type,"💬")
            st.info(f"{icon} {n.message[:110]}{'...' if len(n.message)>110 else ''}")
        if st.button("Mark all read"):
            mark_notifications_read()
            st.rerun()

    st.markdown("---")
    st.caption("Set RAPID_JOB_API_KEY in .env for live jobs")


# ─── Hero ──────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="hero">
    <h1>AI Career Assistant</h1>
    <p>Intelligent job matching &nbsp;·&nbsp; Skill gap analysis &nbsp;·&nbsp; Personalized coaching</p>
</div>
""", unsafe_allow_html=True)


# ─── Tabs ─────────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "   Job Finder   ",
    "  Skills Dashboard  ",
    "  Career Coach  ",
    "   Analytics   ",
    "  Manage Jobs  ",
])


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 1 — JOB FINDER
# ══════════════════════════════════════════════════════════════════════════════

with tab1:

    # ── No resume state ───────────────────────────────────────────────────────
    if uploaded_file is None:
        st.markdown("""
        <div class="empty-state">
            <div class="big-icon">📄</div>
            <h3>Upload your resume to get started</h3>
            <p>Use the sidebar to upload a DOCX or PDF file</p>
        </div>""", unsafe_allow_html=True)
        st.stop()

    # ── Parse resume ──────────────────────────────────────────────────────────
    os.makedirs("uploads", exist_ok=True)
    file_path = os.path.join("uploads", uploaded_file.name)
    with open(file_path, "wb") as _f:
        _f.write(uploaded_file.getbuffer())

    try:
        resume_text = parse_resume(file_path)
    except Exception as e:
        st.error(f"Could not parse resume: {e}")
        st.stop()

    resume_skills = extract_skills_semantic(resume_text)

    # ── Resume card ───────────────────────────────────────────────────────────
    with st.expander("Resume Analysis", expanded=True):
        rc1, rc2 = st.columns([2,1])
        with rc1:
            st.markdown(f"**Parsed:** `{uploaded_file.name}`")
            st.markdown("**Detected Skills:**")
            if resume_skills:
                st.markdown(tag_html(resume_skills), unsafe_allow_html=True)
            else:
                st.warning("No known skills detected — try enriching your resume content.")
        with rc2:
            st.markdown(f"**Experience:** {experience_years} yrs &nbsp;|&nbsp; **Role:** {job_search_query}")
            gen_path = optimize_resume(file_path, [], [
                "Add a Professional Summary at the top.",
                "Quantify achievements with numbers.",
                "Include ATS-friendly keywords.",
            ], preferred_role=job_search_query)
            with open(gen_path, "rb") as _f:
                st.download_button(
                    "Download AI-Enhanced Resume",
                    _f,
                    file_name=f"Enhanced_{uploaded_file.name}",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Search controls ───────────────────────────────────────────────────────
    sc1, sc2 = st.columns([4,1])
    with sc1:
        search_clicked = st.button("Find & Match Jobs", use_container_width=True)
    with sc2:
        sort_opt = st.selectbox("Sort", ["Best Match","Newest"], label_visibility="collapsed")

    if search_clicked:
        progress = st.progress(0, text="Connecting to job API...")
        import time
        time.sleep(0.3); progress.progress(20, text="Fetching live listings...")
        jobs_raw = fetch_jobs(job_search_query, preferred_location)
        progress.progress(60, text="Calculating AI match scores...")
        st.session_state["jobs"] = jobs_raw
        st.session_state["sq"]   = job_search_query
        st.session_state["rl"]   = preferred_location
        time.sleep(0.3); progress.progress(100, text="Done!")
        time.sleep(0.4); progress.empty()

    # ── Results ───────────────────────────────────────────────────────────────
    if "jobs" in st.session_state and st.session_state["jobs"] is not None:
        jobs = st.session_state["jobs"]
        sq   = st.session_state.get("sq", job_search_query)

        if not jobs:
            st.warning("No jobs found. Check your API key or try a different query.")
        else:
            # Score all
            scored = []
            for job in jobs[:10]:
                desc       = job.get("job_description") or ""
                jloc       = job.get("job_location") or ""
                jskills    = extract_skills_semantic(desc)
                sr         = calculate_weighted_score(
                    resume_text, desc, resume_skills, jskills,
                    preferred_location=preferred_location,
                    job_location=jloc,
                    preferred_role=sq,
                )
                final      = personalization_boost(jskills, sr["total_score"])
                scored.append((job, jskills, sr, final))
                update_skill_gap_db(resume_skills, jskills)

            if sort_opt == "Best Match":
                scored.sort(key=lambda x: x[3], reverse=True)

            avg_sc = sum(s for _,_,_,s in scored) / len(scored)

            # KPI row
            k1, k2, k3 = st.columns(3)
            k1.metric("Jobs Found", len(scored))
            k2.metric("Avg Match Score", f"{avg_sc:.1f}%")
            k3.metric("Strong Matches", sum(1 for _,_,_,s in scored if s >= 75))

            st.markdown('<div class="sec-hdr">Live Job Matches</div>', unsafe_allow_html=True)

            for idx, (job, jskills, sr, final) in enumerate(scored):
                title      = job.get("job_title") or "Unknown Title"
                company    = job.get("employer_name") or "Unknown"
                location   = job.get("job_location") or "N/A"
                apply_link = job.get("job_apply_link") or "#"
                job_id     = job.get("job_id") or f"job_{idx}"
                description= job.get("job_description") or ""
                missing    = [s for s in jskills if s not in resume_skills]
                sc         = score_color(final)
                sl         = score_label(final)

                # ── Job card ─────────────────────────────────────────────────
                st.markdown(f"""
                <div class="job-card" style="animation-delay:{idx*0.06}s;">
                  <div style="display:flex;gap:16px;align-items:flex-start;">
                    <div style="flex:1;min-width:0;">
                      <div style="font-size:1.05rem;font-weight:700;color:#f1f5f9;
                                  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                        {title}
                      </div>
                      <div style="color:#64748b;font-size:0.85rem;margin:4px 0 10px;">
                        {company} &nbsp;|&nbsp; {location}
                      </div>
                      <div style="margin-bottom:12px;">{tag_html(jskills[:7])}</div>
                      {sbar("Skill Match",  sr["skill_score"],      "#3b82f6")}
                      {sbar("Role Fit",     sr["role_score"],       "#8b5cf6")}
                      {sbar("Experience",   sr["experience_score"], "#10b981")}
                      {sbar("Location",     sr["location_score"],   "#f59e0b")}
                    </div>
                    <div style="text-align:center;flex-shrink:0;">
                      <div class="score-ring" style="border-color:{sc};color:{sc};">
                        {final:.0f}%
                      </div>
                      <div style="color:{sc};font-size:0.72rem;font-weight:600;
                                  margin-top:5px;white-space:nowrap;">{sl}</div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # ── Expander details ─────────────────────────────────────────
                with st.expander(f"Details — {title[:45]}"):
                    det1, det2 = st.columns([3,2])
                    with det1:
                        st.markdown("**Job Summary**")
                        short = "\n".join(description.split("\n")[:6])
                        st.write(short + ("..." if len(description.split("\n")) > 6 else ""))

                    with det2:
                        if missing:
                            st.markdown("**Missing Skills**")
                            st.markdown(tag_html(missing, miss=True), unsafe_allow_html=True)
                            for skill in missing[:2]:
                                course = get_course_for_skill(skill)
                                if course:
                                    st.markdown(f"[Learn {skill} →]({course[1]})")

                            opt_path = optimize_resume(
                                file_path, missing,
                                ["Tailor summary to role keywords.",
                                 "Quantify achievements with numbers."],
                                preferred_role=sq,
                            )
                            with open(opt_path, "rb") as _f:
                                st.download_button(
                                    "Download Tailored Resume",
                                    _f,
                                    file_name=f"Tailored_{title[:15]}_{uploaded_file.name}",
                                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                    key=f"dl_{job_id}",
                                )
                        else:
                            st.success("You have all critical skills for this job!")

                    st.markdown("---")
                    act1, act2, act3 = st.columns(3)
                    with act1:
                        st.markdown(
                            f'<a href="{apply_link}" class="apply-btn" target="_blank">Apply Now</a>',
                            unsafe_allow_html=True,
                        )

                    _db2 = SessionLocal()
                    try:
                        with act2:
                            if st.button("Bookmark", key=f"bm_{job_id}"):
                                ex = _db2.query(DBJob).filter(DBJob.job_id == job_id).first()
                                if ex:
                                    ex.status = "saved"
                                else:
                                    _db2.add(DBJob(
                                        job_id=job_id, title=title, company=company,
                                        location=location, description=description,
                                        apply_link=apply_link, match_score=final,
                                        status="saved",
                                        skill_score=sr["skill_score"],
                                        role_score=sr["role_score"],
                                        experience_score=sr["experience_score"],
                                        location_score=sr["location_score"],
                                    ))
                                _db2.commit()
                                log_activity(job_id, "bookmark", title, jskills, final)
                                st.success("Bookmarked!")

                        with act3:
                            if st.button("Not Interested", key=f"ig_{job_id}"):
                                ex = _db2.query(DBJob).filter(DBJob.job_id == job_id).first()
                                if ex:
                                    ex.status = "ignored"
                                else:
                                    _db2.add(DBJob(
                                        job_id=job_id, title=title, company=company,
                                        location=location, description=description,
                                        apply_link=apply_link, match_score=final,
                                        status="ignored",
                                        skill_score=sr["skill_score"],
                                        role_score=sr["role_score"],
                                        experience_score=sr["experience_score"],
                                        location_score=sr["location_score"],
                                    ))
                                _db2.commit()
                                log_activity(job_id, "ignore", title, jskills, final)
                                st.info("Marked as not interested.")
                    finally:
                        _db2.close()

                st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 2 — SKILLS DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

with tab2:
    st.markdown('<div class="sec-hdr">Skills Intelligence Dashboard</div>', unsafe_allow_html=True)

    top_gaps   = get_top_skill_gaps(10)
    all_demand = get_all_skill_demand()

    if not top_gaps and not all_demand:
        st.markdown("""
        <div class="empty-state">
            <div class="big-icon">📊</div>
            <h3>No data yet</h3>
            <p>Search for jobs first to populate skill analytics</p>
        </div>""", unsafe_allow_html=True)
    else:
        if top_gaps:
            df_g = pd.DataFrame(top_gaps)
            fig  = go.Figure()
            fig.add_trace(go.Bar(
                x=df_g["skill"],
                y=df_g["missing_count"],
                name="Missing from your resume",
                marker_color="#ef4444",
                text=df_g["missing_count"],
                textposition="auto",
            ))
            fig.add_trace(go.Bar(
                x=df_g["skill"],
                y=df_g["demand_count"] - df_g["missing_count"],
                name="You already have it",
                marker_color="#10b981",
                text=df_g["demand_count"] - df_g["missing_count"],
                textposition="auto",
            ))
            fig.update_layout(
                barmode="stack",
                title=dict(text="Your Skill Gaps vs Market Demand", font=dict(color="#94a3b8")),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94a3b8"),
                legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.12),
                xaxis=dict(gridcolor="#1e293b"),
                yaxis=dict(gridcolor="#1e293b", title="Job Count"),
                margin=dict(t=60,b=0,l=0,r=0), height=360,
            )
            st.plotly_chart(fig, use_container_width=True)

            st.markdown('<div class="sec-hdr">Learning Roadmap</div>', unsafe_allow_html=True)
            for gap in top_gaps:
                course = get_course_for_skill(gap["skill"])
                col_a, col_b, col_c, col_d = st.columns([2, 1, 1, 3])
                col_a.markdown(f"**{gap['skill']}**")
                col_b.markdown(f"Missing: `{gap['missing_count']}x`")
                col_c.markdown(f"Demand: `{gap['demand_count']}x`")
                if course:
                    col_d.markdown(f"[{course[0]}]({course[1]})")
                else:
                    col_d.markdown("—")

        if all_demand:
            st.markdown("---")
            df_d = pd.DataFrame(all_demand)
            fig2 = px.bar(df_d, x="skill", y="demand",
                          color="demand", color_continuous_scale="Blues",
                          title="Top Skills in Market Demand")
            fig2.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94a3b8"), coloraxis_showscale=False,
                title=dict(font=dict(color="#94a3b8")),
                xaxis=dict(gridcolor="#1e293b"),
                yaxis=dict(gridcolor="#1e293b"),
                margin=dict(t=50,b=0,l=0,r=0), height=320,
            )
            st.plotly_chart(fig2, use_container_width=True)

        preferred = get_preferred_skills()
        disliked  = get_disliked_skills()
        if preferred or disliked:
            st.markdown('<div class="sec-hdr">Your Personalization Profile</div>', unsafe_allow_html=True)
            p1, p2 = st.columns(2)
            with p1:
                st.markdown("**Preferred skills** (from bookmarks)")
                st.markdown(tag_html(preferred) if preferred else "_Bookmark jobs to build this_",
                            unsafe_allow_html=True)
            with p2:
                st.markdown("**Avoided skills** (from ignores)")
                st.markdown(tag_html(disliked, miss=True) if disliked else "_Mark 'Not Interested' to build this_",
                            unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 3 — CAREER COACH
# ══════════════════════════════════════════════════════════════════════════════

with tab3:
    st.markdown('<div class="sec-hdr">AI Career Coach</div>', unsafe_allow_html=True)
    st.markdown("<p style='color:#64748b;margin-top:-8px;'>Personalized advice based on your profile and market data.</p>",
                unsafe_allow_html=True)

    if uploaded_file is None:
        st.markdown("""
        <div class="empty-state">
            <div class="big-icon">🤖</div>
            <h3>Upload your resume to unlock coaching</h3>
            <p>The AI Coach analyses your skills vs. market demand</p>
        </div>""", unsafe_allow_html=True)
    else:
        top_gaps = get_top_skill_gaps(6)
        avg_score = 0.0
        if "jobs" in st.session_state and st.session_state["jobs"]:
            _scores = []
            for _j in st.session_state["jobs"][:10]:
                _d  = _j.get("job_description") or ""
                _js = extract_skills_semantic(_d)
                _sr = calculate_weighted_score(
                    resume_text, _d, resume_skills, _js,
                    preferred_location, _j.get("job_location",""), job_search_query,
                )
                _scores.append(_sr["total_score"])
            avg_score = sum(_scores) / len(_scores) if _scores else 0.0

        advice = generate_career_advice(resume_skills, job_search_query, avg_score, top_gaps)

        TYPE_COLORS = {
            "success": "#10b981",
            "warning": "#f59e0b",
            "error":   "#ef4444",
            "tip":     "#3b82f6",
            "course":  "#8b5cf6",
            "info":    "#64748b",
        }

        coach_html = ""
        for a in advice:
            color = TYPE_COLORS.get(a["type"], "#64748b")
            link_html = f'<a class="coach-link" href="{a["link"]}" target="_blank">Learn more →</a>' if a.get("link") else ""
            coach_html += f"""<div class="coach-card" style="border-color:{color};"><div class="coach-icon">{a["icon"]}</div><div class="coach-text"><div>{a["message"]}</div>{link_html}</div></div>"""
        st.markdown(coach_html, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 4 — ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════

with tab4:
    st.markdown('<div class="sec-hdr">Analytics Dashboard</div>', unsafe_allow_html=True)

    _db3 = SessionLocal()
    try:
        all_jobs = _db3.query(DBJob).all()
        if not all_jobs:
            st.markdown("""
            <div class="empty-state">
                <div class="big-icon">📈</div>
                <h3>No data yet</h3>
                <p>Search for and interact with jobs to see analytics</p>
            </div>""", unsafe_allow_html=True)
        else:
            stats = get_interaction_stats()
            k1,k2,k3,k4,k5 = st.columns(5)
            k1.metric("Total Jobs",   len(all_jobs))
            k2.metric("Bookmarked",   stats["bookmarked"])
            k3.metric("Ignored",      stats["ignored"])
            k4.metric("Applied",      stats["applied"])
            k5.metric("Auto-Saved",   sum(1 for j in all_jobs if j.status=="auto_saved"))

            st.markdown("---")
            scores = [j.match_score for j in all_jobs if j.match_score is not None]
            if scores:
                ch1, ch2 = st.columns(2)
                with ch1:
                    fig_h = go.Figure(go.Histogram(
                        x=scores, nbinsx=10,
                        marker_color="#3b82f6",
                        marker_line=dict(color="#1e3a8a", width=1),
                    ))
                    fig_h.update_layout(
                        title=dict(text="Match Score Distribution", font=dict(color="#94a3b8")),
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#94a3b8"),
                        xaxis=dict(title="Score", gridcolor="#1e293b"),
                        yaxis=dict(title="Count", gridcolor="#1e293b"),
                        margin=dict(t=50,b=0,l=0,r=0), height=300,
                    )
                    st.plotly_chart(fig_h, use_container_width=True)

                with ch2:
                    sc = Counter(j.status for j in all_jobs)
                    fig_p = go.Figure(go.Pie(
                        labels=list(sc.keys()),
                        values=list(sc.values()),
                        hole=0.5,
                        marker=dict(colors=["#3b82f6","#10b981","#ef4444","#f59e0b","#8b5cf6"]),
                    ))
                    fig_p.update_layout(
                        title=dict(text="Job Status Breakdown", font=dict(color="#94a3b8")),
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#94a3b8"),
                        legend=dict(bgcolor="rgba(0,0,0,0)"),
                        margin=dict(t=50,b=0,l=0,r=0), height=300,
                    )
                    st.plotly_chart(fig_p, use_container_width=True)

            has_bd = any(j.skill_score for j in all_jobs)
            if has_bd:
                st.markdown('<div class="sec-hdr">Score Dimensions Radar</div>', unsafe_allow_html=True)
                dims  = ["Skill", "Role", "Experience", "Location"]
                avgs  = [
                    sum(j.skill_score or 0  for j in all_jobs) / len(all_jobs),
                    sum(j.role_score or 0   for j in all_jobs) / len(all_jobs),
                    sum(j.experience_score or 0 for j in all_jobs) / len(all_jobs),
                    sum(j.location_score or 0  for j in all_jobs) / len(all_jobs),
                ]
                fig_r = go.Figure(go.Scatterpolar(
                    r=avgs + [avgs[0]],
                    theta=dims + [dims[0]],
                    fill="toself",
                    line_color="#3b82f6",
                    fillcolor="rgba(59,130,246,0.12)",
                ))
                fig_r.update_layout(
                    polar=dict(
                        bgcolor="rgba(0,0,0,0)",
                        radialaxis=dict(visible=True, range=[0,100], gridcolor="#1e293b", color="#475569"),
                        angularaxis=dict(color="#94a3b8"),
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#94a3b8"),
                    margin=dict(t=20,b=20,l=40,r=40),
                    height=340, showlegend=False,
                )
                r1, r2 = st.columns([1,1])
                with r1:
                    st.plotly_chart(fig_r, use_container_width=True)
                with r2:
                    st.markdown("**Average per dimension:**")
                    for d, v in zip(dims, avgs):
                        c = score_color(v)
                        st.markdown(f"""
                        <div style="display:flex;justify-content:space-between;padding:10px 0;
                                    border-bottom:1px solid #1e293b;">
                            <span style="color:#94a3b8;">{d} Match</span>
                            <span style="color:{c};font-weight:700;">{v:.1f}%</span>
                        </div>""", unsafe_allow_html=True)

            st.markdown("---")
            co = Counter(j.company for j in all_jobs if j.company).most_common(10)
            if co:
                df_co = pd.DataFrame(co, columns=["Company","Count"])
                fig_co = px.bar(df_co, x="Count", y="Company", orientation="h",
                                color="Count", color_continuous_scale="Blues",
                                title="Jobs by Company")
                fig_co.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#94a3b8"), coloraxis_showscale=False,
                    title=dict(font=dict(color="#94a3b8")),
                    yaxis=dict(autorange="reversed", gridcolor="#1e293b"),
                    xaxis=dict(gridcolor="#1e293b"),
                    margin=dict(t=50,b=0,l=0,r=0), height=320,
                )
                st.plotly_chart(fig_co, use_container_width=True)
    finally:
        _db3.close()


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 5 — MANAGE JOBS
# ══════════════════════════════════════════════════════════════════════════════

with tab5:
    st.markdown('<div class="sec-hdr">Manage Jobs</div>', unsafe_allow_html=True)

    _db4 = SessionLocal()
    try:
        all_db = _db4.query(DBJob).all()

        f1, f2, f3 = st.columns(3)
        fil_status = f1.selectbox("Filter Status",
                                   ["All","saved","auto_saved","found","ignored"])
        sort_by    = f2.selectbox("Sort by", ["Match Score","Date Added"])
        min_sc     = f3.slider("Min Score", 0, 100, 0)

        filtered = all_db
        if fil_status != "All":
            filtered = [j for j in filtered if j.status == fil_status]
        filtered = [j for j in filtered if (j.match_score or 0) >= min_sc]
        if sort_by == "Match Score":
            filtered.sort(key=lambda x: x.match_score or 0, reverse=True)
        else:
            filtered.sort(key=lambda x: x.created_at or datetime.min, reverse=True)

        st.markdown(f"**{len(filtered)} job(s) shown**")
        st.markdown("---")

        if not filtered:
            st.markdown("""
            <div class="empty-state">
                <div class="big-icon">📂</div>
                <h3>No jobs match these filters</h3>
                <p>Try changing the status filter or minimum score</p>
            </div>""", unsafe_allow_html=True)
        else:
            for j in filtered:
                sc = score_color(j.match_score or 0)
                st.markdown(f"""
                <div class="job-row">
                  <div style="flex:1;min-width:0;">
                    <div class="job-row-title">{j.title or "Unknown"}</div>
                    <div class="job-row-sub">{j.company or "?"} &nbsp;|&nbsp; {j.location or "N/A"}</div>
                  </div>
                  <div style="display:flex;align-items:center;gap:12px;flex-shrink:0;">
                    <div style="color:{sc};font-weight:700;font-size:0.95rem;">
                      {j.match_score or 0:.1f}%
                    </div>
                    {status_badge(j.status)}
                  </div>
                </div>""", unsafe_allow_html=True)

                with st.expander(f"Actions — {(j.title or '')[:50]}"):
                    if j.apply_link:
                        st.markdown(
                            f'<a href="{j.apply_link}" class="apply-btn" target="_blank">Apply Now</a><br><br>',
                            unsafe_allow_html=True,
                        )
                    b1, b2, b3 = st.columns(3)
                    with b1:
                        if j.status != "saved" and st.button("Bookmark", key=f"mg_bm_{j.id}"):
                            j.status = "saved"; _db4.commit(); st.rerun()
                    with b2:
                        if j.status != "ignored" and st.button("Ignore", key=f"mg_ig_{j.id}"):
                            j.status = "ignored"; _db4.commit(); st.rerun()
                    with b3:
                        if st.button("Delete", key=f"mg_del_{j.id}"):
                            _db4.delete(j); _db4.commit(); st.rerun()
    finally:
        _db4.close()
