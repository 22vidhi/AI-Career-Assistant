"""
Real AI Agent
==============
Genuine decision-making agent — not just a cron job.

Decision Loop:
  1. Fetch new jobs
  2. Score each job with weighted scorer
  3. If score > 80 → create high-match notification
  4. If same skills keep coming up missing → suggest course
  5. If no good jobs found → mutate query and retry
  6. Learn from user bookmarks to adjust future queries
  7. Auto-save high-match jobs
"""

import time
import glob
import os
from datetime import datetime
from database import SessionLocal, Job, UserProfile, Notification, init_db
from modules.job_fetcher import fetch_jobs
from modules.scorer import calculate_weighted_score, extract_skills_semantic, ALL_KNOWN_SKILLS
from modules.career_coach import update_skill_gap_db, create_notification, get_top_skill_gaps
from modules.personalization import get_preferred_skills, personalization_boost
from modules.resume_parser import parse_resume

CHECK_INTERVAL_HOURS = 1

# ── Query mutation strategies ─────────────────────────────────────────────────
QUERY_MUTATIONS = {
    "Data Scientist": ["ML Engineer", "Machine Learning Engineer", "Data Analyst", "AI Engineer"],
    "Python Developer": ["Backend Engineer", "Software Engineer Python", "Django Developer", "FastAPI Developer"],
    "Frontend Developer": ["React Developer", "UI Engineer", "Web Developer", "JavaScript Developer"],
    "DevOps Engineer": ["Cloud Engineer", "Platform Engineer", "SRE", "Infrastructure Engineer"],
    "Software Engineer": ["Full Stack Developer", "Backend Developer", "Product Engineer"],
}

HIGH_MATCH_THRESHOLD = 80.0
AUTO_SAVE_THRESHOLD  = 60.0
SKILL_GAP_ALERT_THRESHOLD = 3  # if a skill is missing 3+ times → suggest course


def get_fallback_queries(base_query: str) -> list:
    for key, mutations in QUERY_MUTATIONS.items():
        if key.lower() in base_query.lower():
            return mutations
    return [f"Senior {base_query}", f"{base_query} Remote", f"Junior {base_query}"]


def run_agent_sync(db):
    print(f"\n{'='*60}")
    print(f"AI Agent: Starting sweep at {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC")

    # ── Load user profile ─────────────────────────────────────────────────────
    profile = db.query(UserProfile).first()
    if not profile:
        print("AI Agent: No user profile. Using default settings.")
        query    = "Python Developer"
        location = "Remote"
        db.add(UserProfile(role=query, location=location))
        db.commit()
        profile = db.query(UserProfile).first()
    else:
        query    = profile.role or "Python Developer"
        location = profile.location or "Remote"

    # ── Load resume ───────────────────────────────────────────────────────────
    resumes = glob.glob("uploads/*.docx") + glob.glob("uploads/*.pdf")
    resume_text = ""
    if resumes:
        resume_path = resumes[0]
        print(f"AI Agent: Loading resume → {resume_path}")
        try:
            resume_text = parse_resume(resume_path)
        except Exception as e:
            print(f"AI Agent: Resume parse error — {e}")
    else:
        print("AI Agent: No resume found. Scoring will use query match only.")

    resume_skills = extract_skills_semantic(resume_text) if resume_text else []
    preferred_skills = get_preferred_skills()

    # ── Fetch jobs ────────────────────────────────────────────────────────────
    print(f"AI Agent: Searching '{query}' in '{location}'...")
    jobs_data = fetch_jobs(query, location)

    # Decision: If no jobs found → mutate query
    if not jobs_data:
        print("AI Agent: No jobs found. Mutating query...")
        fallback_queries = get_fallback_queries(query)
        for alt_query in fallback_queries:
            print(f"AI Agent: Trying '{alt_query}'...")
            jobs_data = fetch_jobs(alt_query, location)
            if jobs_data:
                create_notification(
                    f"AI Agent switched search to '{alt_query}' because '{query}' returned no results.",
                    "query_change"
                )
                break

    # ── Process jobs ──────────────────────────────────────────────────────────
    new_count     = 0
    high_match    = 0
    all_scores    = []

    for item in jobs_data:
        job_id = item.get("job_id")
        if not job_id:
            continue

        existing = db.query(Job).filter(Job.job_id == job_id).first()
        if existing:
            continue  # already in DB

        description  = item.get("job_description") or ""
        job_location = item.get("job_location") or ""
        job_title    = item.get("job_title") or "Unknown"
        job_skills   = extract_skills_semantic(description)

        # Weighted scoring
        score_result = calculate_weighted_score(
            resume_text, description,
            resume_skills, job_skills,
            preferred_location=location,
            job_location=job_location,
            preferred_role=query,
        )
        total_score = score_result["total_score"]

        # Personalization boost
        total_score = personalization_boost(job_skills, total_score)
        all_scores.append(total_score)

        # Update skill gap tracking
        update_skill_gap_db(resume_skills, job_skills)

        # Determine status
        status = "found"
        if total_score >= HIGH_MATCH_THRESHOLD:
            status = "auto_saved"
            high_match += 1
            create_notification(
                f"🔥 High match found! '{job_title}' — {total_score:.1f}% match. Apply now!",
                "high_match",
                job_id=job_id,
            )
            print(f"AI Agent: HIGH MATCH ({total_score:.1f}%) → {job_title}")
        elif total_score >= AUTO_SAVE_THRESHOLD:
            status = "auto_saved"

        new_job = Job(
            job_id=job_id,
            title=job_title,
            company=item.get("employer_name") or "Unknown",
            location=job_location,
            description=description,
            apply_link=item.get("job_apply_link") or "",
            match_score=total_score,
            skill_score=score_result["skill_score"],
            role_score=score_result["role_score"],
            experience_score=score_result["experience_score"],
            location_score=score_result["location_score"],
            status=status,
        )
        db.add(new_job)
        new_count += 1

    db.commit()

    # ── Decision: Skill gap course suggestions ────────────────────────────────
    top_gaps = get_top_skill_gaps(n=3)
    for gap in top_gaps:
        if gap["missing_count"] >= SKILL_GAP_ALERT_THRESHOLD:
            from modules.scorer import COURSE_RECOMMENDATIONS
            course = COURSE_RECOMMENDATIONS.get(gap["skill"].lower())
            if course:
                create_notification(
                    f"📚 Skill gap alert: '{gap['skill']}' is missing in {gap['missing_count']} jobs. "
                    f"Learn it here: {course[0]} ({course[1]})",
                    "course_suggest"
                )

    # ── Decision: Overall score feedback ─────────────────────────────────────
    if all_scores:
        avg = sum(all_scores) / len(all_scores)
        if avg < 40:
            create_notification(
                f"⚠️ Average match score is low ({avg:.1f}%). "
                "Consider upskilling in the top missing skills or broadening your search.",
                "low_score"
            )

    # ── Update profile timestamp ──────────────────────────────────────────────
    profile.agent_last_run = datetime.utcnow()
    db.commit()

    print(f"AI Agent: Done. Added {new_count} jobs | {high_match} high matches found.")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    init_db()
    db = SessionLocal()
    try:
        while True:
            run_agent_sync(db)
            print(f"AI Agent: Sleeping {CHECK_INTERVAL_HOURS}h...")
            time.sleep(CHECK_INTERVAL_HOURS * 3600)
    except KeyboardInterrupt:
        print("AI Agent: Stopped.")
    finally:
        db.close()
