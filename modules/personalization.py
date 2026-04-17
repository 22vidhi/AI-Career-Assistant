"""
Personalization Engine
========================
Learns from user feedback (bookmarks / ignores) to:
- Boost scores for jobs similar to bookmarked ones
- Down-weight jobs similar to ignored ones
- Extract preferred skills from bookmarked jobs
"""

from database import SessionLocal, UserActivity, Job as DBJob
from modules.scorer import extract_skills_semantic
from collections import Counter


def log_activity(job_id: str, action: str, job_title: str,
                 job_skills: list, match_score: float):
    """Record a user action for learning."""
    db = SessionLocal()
    try:
        activity = UserActivity(
            job_id=job_id,
            action=action,
            job_title=job_title,
            job_skills=",".join(job_skills),
            match_score=match_score,
        )
        db.add(activity)
        db.commit()
    finally:
        db.close()


def get_preferred_skills(top_n: int = 10) -> list:
    """
    Return skills that frequently appeared in bookmarked jobs.
    These represent skills the user cares about most.
    """
    db = SessionLocal()
    try:
        bookmarks = db.query(UserActivity).filter(
            UserActivity.action.in_(["bookmark", "apply"])
        ).all()
        skill_counter = Counter()
        for b in bookmarks:
            skills = [s.strip() for s in b.job_skills.split(",") if s.strip()]
            for s in skills:
                skill_counter[s] += 1
        return [s for s, _ in skill_counter.most_common(top_n)]
    finally:
        db.close()


def get_disliked_skills(top_n: int = 5) -> list:
    """Return skills from consistently ignored jobs."""
    db = SessionLocal()
    try:
        ignored = db.query(UserActivity).filter(
            UserActivity.action == "ignore"
        ).all()
        skill_counter = Counter()
        for b in ignored:
            skills = [s.strip() for s in b.job_skills.split(",") if s.strip()]
            for s in skills:
                skill_counter[s] += 1
        return [s for s, _ in skill_counter.most_common(top_n)]
    finally:
        db.close()


def personalization_boost(job_skills: list, base_score: float) -> float:
    """
    Adjust base score based on user preference history.
    +2 for each preferred skill, -2 for each disliked skill.
    Max ±15 adjustment.
    """
    preferred = set(get_preferred_skills())
    disliked  = set(get_disliked_skills())
    boost = 0.0
    for skill in job_skills:
        if skill in preferred:
            boost += 2.0
        if skill in disliked:
            boost -= 2.0
    boost = max(-15.0, min(15.0, boost))
    return round(min(100.0, max(0.0, base_score + boost)), 1)


def get_interaction_stats() -> dict:
    """Return overall stats for the analytics dashboard."""
    db = SessionLocal()
    try:
        all_activity = db.query(UserActivity).all()
        stats = Counter(a.action for a in all_activity)
        return {
            "bookmarked": stats.get("bookmark", 0),
            "ignored":    stats.get("ignore", 0),
            "applied":    stats.get("apply", 0),
            "viewed":     stats.get("view", 0),
        }
    finally:
        db.close()
