"""
Career Coach Module
====================
Provides personalized, intelligent career advice based on:
- User's skill gaps across all viewed jobs
- Feedback history (bookmarks / ignores)
- Score trends
"""

from database import SessionLocal, SkillGap, UserActivity, Job as DBJob, Notification
from modules.scorer import COURSE_RECOMMENDATIONS, ALL_KNOWN_SKILLS
from collections import Counter
from datetime import datetime


def update_skill_gap_db(user_skills: list, job_skills: list):
    """Update the SkillGap table based on the latest job search."""
    db = SessionLocal()
    try:
        for skill in job_skills:
            row = db.query(SkillGap).filter(SkillGap.skill == skill).first()
            if not row:
                row = SkillGap(skill=skill, demand_count=0, missing_count=0)
                db.add(row)
            row.demand_count += 1
            if skill not in user_skills:
                row.missing_count += 1
            row.last_seen = datetime.utcnow()
        db.commit()
    finally:
        db.close()


def get_top_skill_gaps(n: int = 8) -> list:
    """Return top N skills that are most missing and most demanded."""
    db = SessionLocal()
    try:
        gaps = db.query(SkillGap).filter(SkillGap.missing_count > 0).order_by(
            SkillGap.missing_count.desc()
        ).limit(n).all()
        return [
            {
                "skill":         g.skill,
                "missing_count": g.missing_count,
                "demand_count":  g.demand_count,
                "gap_ratio":     round(g.missing_count / max(1, g.demand_count) * 100, 1),
            }
            for g in gaps
        ]
    finally:
        db.close()


def get_all_skill_demand() -> list:
    """Return all skills with demand stats for the dashboard chart."""
    db = SessionLocal()
    try:
        rows = db.query(SkillGap).order_by(SkillGap.demand_count.desc()).limit(15).all()
        return [{"skill": r.skill, "demand": r.demand_count, "missing": r.missing_count} for r in rows]
    finally:
        db.close()


def generate_career_advice(user_skills: list, preferred_role: str,
                            avg_score: float, top_gaps: list) -> list:
    """
    Generate personalized, actionable career coaching messages.
    Returns a list of advice dicts with type, message, and optional link.
    """
    advice = []

    # ── Score-based feedback ──────────────────────────────────────────────────
    if avg_score >= 80:
        advice.append({
            "type": "success",
            "icon": "🏆",
            "message": f"Excellent! Your average match score is {avg_score:.1f}%. "
                       "You are highly competitive for your target roles. "
                       "Focus on applying and tailoring your resume per application.",
            "link": None,
        })
    elif avg_score >= 60:
        advice.append({
            "type": "warning",
            "icon": "📈",
            "message": f"Your average match is {avg_score:.1f}%. You're on the right track! "
                       "Add 2-3 missing skills to break into the 80%+ range.",
            "link": None,
        })
    else:
        advice.append({
            "type": "error",
            "icon": "🎯",
            "message": f"Your average match is {avg_score:.1f}%. The gap is bridgeable — "
                       "focus on building the top 3 missing skills listed below.",
            "link": None,
        })

    # ── Role-specific advice ─────────────────────────────────────────────────
    role_lower = preferred_role.lower()
    if "data scientist" in role_lower or "ml" in role_lower:
        if "Machine Learning" not in user_skills:
            advice.append({
                "type": "tip",
                "icon": "🤖",
                "message": "For Data Scientist roles, Machine Learning is non-negotiable. "
                           "Start with Andrew Ng's ML course.",
                "link": "https://www.coursera.org/learn/machine-learning",
            })
        if "SQL" not in user_skills:
            advice.append({
                "type": "tip",
                "icon": "🗄️",
                "message": "SQL is expected in 90% of Data Science job descriptions. "
                           "Invest 2 weeks in SQL mastery.",
                "link": "https://mode.com/sql-tutorial/",
            })

    if "backend" in role_lower or "engineer" in role_lower or "developer" in role_lower:
        if "Docker" not in user_skills:
            advice.append({
                "type": "tip",
                "icon": "🐳",
                "message": "Docker is required in most backend engineering roles today. "
                           "Learn containerization basics in a weekend.",
                "link": "https://docker-curriculum.com/",
            })

    # ── Course suggestions for top gaps ─────────────────────────────────────
    for gap in top_gaps[:4]:
        skill = gap["skill"]
        course = COURSE_RECOMMENDATIONS.get(skill.lower())
        if course:
            advice.append({
                "type": "course",
                "icon": "📚",
                "message": f"Add **{skill}** (missing in {gap['missing_count']} of your searched jobs). "
                           f"Recommended: {course[0]}",
                "link": course[1],
            })

    # ── Portfolio advice ──────────────────────────────────────────────────────
    advice.append({
        "type": "info",
        "icon": "💼",
        "message": "Build 2-3 GitHub projects that showcase your top skills. "
                   "Recruiters prioritize demonstrated skills over listed ones.",
        "link": "https://github.com/",
    })

    advice.append({
        "type": "info",
        "icon": "🔗",
        "message": "Optimize your LinkedIn with the same keywords from job descriptions. "
                   "Recruiters search by skill tags, not just job titles.",
        "link": "https://www.linkedin.com/",
    })

    return advice


def create_notification(message: str, notif_type: str, job_id: str = None):
    """Store a smart notification in the DB."""
    db = SessionLocal()
    try:
        notif = Notification(
            message=message,
            notif_type=notif_type,
            job_id=job_id,
        )
        db.add(notif)
        db.commit()
    finally:
        db.close()


def get_unread_notifications(limit: int = 10) -> list:
    """Fetch unread notifications."""
    db = SessionLocal()
    try:
        notifs = db.query(Notification).filter(
            Notification.is_read == False
        ).order_by(Notification.created_at.desc()).limit(limit).all()
        return notifs
    finally:
        db.close()


def mark_notifications_read():
    db = SessionLocal()
    try:
        db.query(Notification).filter(Notification.is_read == False).update({"is_read": True})
        db.commit()
    finally:
        db.close()
