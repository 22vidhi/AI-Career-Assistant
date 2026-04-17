"""
Weighted Scoring Engine
========================
Score = 50% Skill Similarity + 20% Role Similarity + 20% Experience Match + 10% Location Match

Uses:
- sentence-transformers for semantic similarity
- TF-IDF cosine for lightweight text comparison
- Rule-based experience & location matching
"""

import re
from sentence_transformers import SentenceTransformer, util

# Load once at module level
_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer('paraphrase-MiniLM-L3-v2')
    return _model


# ─── Skill Taxonomy & Synonyms ──────────────────────────────────────────────

SKILL_SYNONYMS = {
    "machine learning": ["ml", "machine learning", "predictive modeling", "statistical modeling"],
    "deep learning": ["dl", "deep learning", "neural network", "neural networks", "cnn", "rnn", "lstm"],
    "python": ["python", "python3", "py"],
    "javascript": ["javascript", "js", "es6", "node.js", "nodejs"],
    "sql": ["sql", "mysql", "postgresql", "postgres", "sqlite", "database querying"],
    "docker": ["docker", "containerization", "containers"],
    "kubernetes": ["kubernetes", "k8s", "container orchestration"],
    "aws": ["aws", "amazon web services", "s3", "ec2", "lambda"],
    "nlp": ["nlp", "natural language processing", "text mining", "text analysis"],
    "data analysis": ["data analysis", "data analytics", "exploratory data analysis", "eda"],
    "pytorch": ["pytorch", "torch"],
    "tensorflow": ["tensorflow", "tf", "keras"],
    "react": ["react", "reactjs", "react.js"],
    "tableau": ["tableau", "data visualization", "dashboarding"],
    "fastapi": ["fastapi", "fast api"],
    "git": ["git", "github", "gitlab", "version control"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration", "devops", "jenkins", "github actions"],
    "spark": ["spark", "apache spark", "pyspark", "big data"],
}

EXPERIENCE_PATTERNS = {
    "senior": 5, "lead": 5, "principal": 7, "architect": 7,
    "mid": 3, "intermediate": 3, "junior": 1, "entry": 0, "intern": 0,
}

COURSE_RECOMMENDATIONS = {
    "machine learning":  ("Andrew Ng's ML Course", "https://www.coursera.org/learn/machine-learning"),
    "deep learning":     ("Deep Learning Specialization", "https://www.coursera.org/specializations/deep-learning"),
    "docker":            ("Docker for Beginners", "https://www.udemy.com/course/docker-tutorial-for-devops-run-docker-containers/"),
    "kubernetes":        ("Kubernetes for Beginners", "https://www.udemy.com/course/learn-kubernetes/"),
    "aws":               ("AWS Cloud Practitioner", "https://aws.amazon.com/training/digital/aws-cloud-practitioner-essentials/"),
    "nlp":               ("NLP with Python", "https://www.coursera.org/learn/python-text-mining"),
    "pytorch":           ("PyTorch for Deep Learning", "https://www.udemy.com/course/pytorch-for-deep-learning-and-computer-vision/"),
    "tensorflow":        ("TensorFlow in Practice", "https://www.coursera.org/specializations/tensorflow-in-practice"),
    "sql":               ("SQL for Data Science", "https://www.coursera.org/learn/sql-for-data-science"),
    "spark":             ("Apache Spark with Python", "https://www.udemy.com/course/apache-spark-with-python-big-data-with-pyspark-and-spark/"),
    "react":             ("React - The Complete Guide", "https://www.udemy.com/course/react-the-complete-guide-incl-redux/"),
    "git":               ("Git & GitHub for Beginners", "https://www.udemy.com/course/git-and-github-bootcamp/"),
    "ci/cd":             ("DevOps CI/CD with Jenkins", "https://www.udemy.com/course/devops-projects/"),
    "tableau":           ("Tableau for Beginners", "https://www.udemy.com/course/tableau10/"),
    "data analysis":     ("Data Analysis with Python", "https://www.coursera.org/learn/data-analysis-with-python"),
}


# ─── Skill Extraction (Semantic + Synonym aware) ─────────────────────────────

ALL_KNOWN_SKILLS = [
    "Python", "SQL", "Machine Learning", "Deep Learning", "NLP", "FastAPI",
    "Docker", "Kubernetes", "AWS", "React", "JavaScript", "Tableau", "PyTorch",
    "TensorFlow", "Spark", "Git", "CI/CD", "Data Analysis", "R", "Scala",
    "MongoDB", "Redis", "Kafka", "Airflow", "dbt", "Power BI", "Excel",
    "Scikit-learn", "Pandas", "NumPy", "Statistics", "A/B Testing",
    "System Design", "REST APIs", "GraphQL", "TypeScript", "Vue.js",
    "Flask", "Django", "Spring Boot", "Java", "C++", "Go", "Rust",
]

def extract_skills_semantic(text: str, skill_list: list = None) -> list:
    """Extract skills using synonym mapping + keyword matching."""
    if skill_list is None:
        skill_list = ALL_KNOWN_SKILLS
    text_lower = text.lower()
    found = []
    for skill in skill_list:
        canonical = skill.lower()
        variants = SKILL_SYNONYMS.get(canonical, [canonical])
        for variant in variants:
            if re.search(r'\b' + re.escape(variant) + r'\b', text_lower):
                found.append(skill)
                break
    return list(set(found))


def get_course_for_skill(skill: str):
    """Return (course_name, url) for a skill if available."""
    return COURSE_RECOMMENDATIONS.get(skill.lower(), None)


# ─── Experience Level Detection ───────────────────────────────────────────────

def detect_experience_level(text: str) -> int:
    """Returns estimated years of experience from text keywords."""
    text_lower = text.lower()
    # Try explicit year mentions e.g. "5+ years", "3 years of experience"
    matches = re.findall(r'(\d+)\+?\s*years?\s+(?:of\s+)?experience', text_lower)
    if matches:
        return max(int(y) for y in matches)
    # Fallback to level keywords
    for keyword, years in EXPERIENCE_PATTERNS.items():
        if keyword in text_lower:
            return years
    return 2  # default mid-level


# ─── Weighted Scoring ─────────────────────────────────────────────────────────

def calculate_weighted_score(resume_text: str, job_description: str,
                              resume_skills: list, job_skills: list,
                              preferred_location: str = "", job_location: str = "",
                              preferred_role: str = "") -> dict:
    """
    Weighted scoring:
      50% → Skill similarity (semantic embeddings)
      20% → Role title similarity
      20% → Experience level match
      10% → Location match
    Returns a dict with total_score and breakdown.
    """
    model = get_model()

    # ── 1. Skill similarity (embedding cosine) ──────────────────────────────
    if resume_text.strip() and job_description.strip():
        resume_emb = model.encode(resume_text[:1024], convert_to_tensor=True)
        job_emb    = model.encode(job_description[:1024], convert_to_tensor=True)
        skill_score = float(util.cos_sim(resume_emb, job_emb).item()) * 100
        skill_score = max(0.0, min(100.0, skill_score))
    else:
        skill_score = 0.0

    # Bonus: exact skill overlap
    if job_skills:
        overlap = len([s for s in resume_skills if s in job_skills]) / len(job_skills)
        skill_score = 0.7 * skill_score + 0.3 * overlap * 100

    # ── 2. Role similarity ───────────────────────────────────────────────────
    if preferred_role:
        role_emb = model.encode(preferred_role, convert_to_tensor=True)
        job_emb2 = model.encode(job_description[:256], convert_to_tensor=True)
        role_score = float(util.cos_sim(role_emb, job_emb2).item()) * 100
        role_score = max(0.0, min(100.0, role_score))
    else:
        role_score = skill_score  # fallback

    # ── 3. Experience match ──────────────────────────────────────────────────
    resume_exp = detect_experience_level(resume_text)
    job_exp    = detect_experience_level(job_description)
    exp_diff   = abs(resume_exp - job_exp)
    experience_score = max(0.0, 100.0 - exp_diff * 20)  # -20 per year gap

    # ── 4. Location match ────────────────────────────────────────────────────
    loc_pref  = preferred_location.lower().strip()
    loc_job   = job_location.lower().strip()

    if not loc_pref or loc_pref in ("remote", "any", ""):
        location_score = 100.0
    elif loc_pref in loc_job or loc_job in loc_pref:
        location_score = 100.0
    elif "remote" in loc_job or "anywhere" in loc_job:
        location_score = 85.0
    else:
        location_score = 30.0

    # ── Final weighted score ─────────────────────────────────────────────────
    total = (
        0.50 * skill_score +
        0.20 * role_score +
        0.20 * experience_score +
        0.10 * location_score
    )

    return {
        "total_score":       round(total, 1),
        "skill_score":       round(skill_score, 1),
        "role_score":        round(role_score, 1),
        "experience_score":  round(experience_score, 1),
        "location_score":    round(location_score, 1),
    }


# ─── Legacy compatibility ─────────────────────────────────────────────────────

def calculate_match_score(resume_text: str, job_description: str) -> float:
    """Legacy function — returns only the total score for backward compat."""
    result = calculate_weighted_score(resume_text, job_description, [], [])
    return result["total_score"]

def calculate_skill_gap(resume_skills: list, job_skills: list) -> list:
    return [s for s in job_skills if s not in resume_skills]
