"""
Smart Resume Optimizer
========================
Generates tailored, role-specific resume improvements — not just
a static list of missing skills. Produces professional bullet points
and a structured AI-enhancement section per job role.
"""

import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
import re


ROLE_BULLET_TEMPLATES = {
    "data scientist": [
        "Developed and deployed end-to-end machine learning pipelines, improving model accuracy by X%.",
        "Performed exploratory data analysis on datasets of 1M+ records using Python (Pandas, NumPy).",
        "Built NLP models for text classification achieving F1-score of X on benchmark datasets.",
        "Collaborated with cross-functional teams to translate business problems into ML solutions.",
        "Optimized model inference using quantization and caching techniques, reducing latency by X%.",
    ],
    "backend engineer": [
        "Designed and implemented RESTful APIs serving 10K+ requests/day with <100ms latency.",
        "Containerized microservices using Docker and deployed to AWS ECS / Kubernetes clusters.",
        "Reduced database query time by X% through query optimization and index tuning.",
        "Implemented CI/CD pipelines using GitHub Actions, reducing deployment time by 40%.",
        "Wrote comprehensive unit & integration tests achieving 90%+ code coverage.",
    ],
    "frontend developer": [
        "Built responsive, accessible React.js applications with 98+ Lighthouse performance scores.",
        "Reduced bundle size by 35% through code splitting and lazy loading strategies.",
        "Led migration from class components to React Hooks, improving code maintainability.",
        "Integrated REST APIs and GraphQL endpoints with optimistic UI updates.",
        "Implemented end-to-end Cypress tests reducing production bugs by 50%.",
    ],
    "devops engineer": [
        "Managed Kubernetes clusters (EKS/GKE) running 200+ microservices in production.",
        "Built multi-stage Docker images reducing image size by 60% and build time by 40%.",
        "Implemented infrastructure-as-code using Terraform across multi-cloud environments.",
        "Set up centralized logging and monitoring with ELK stack and Grafana dashboards.",
        "Reduced mean time to recovery (MTTR) from 45 minutes to <10 minutes.",
    ],
    "default": [
        "Led cross-functional projects delivering measurable business impact.",
        "Collaborated with stakeholders to define requirements and deliver solutions on schedule.",
        "Improved team processes through automation, reducing manual effort by X hours/week.",
        "Documented technical systems and knowledge, improving team onboarding efficiency.",
    ],
}

SUMMARY_TEMPLATES = {
    "data scientist": (
        "Results-driven Data Scientist with expertise in machine learning, statistical analysis, "
        "and data-driven decision making. Proven track record of building scalable ML pipelines "
        "and extracting actionable insights from complex datasets."
    ),
    "backend engineer": (
        "Experienced Backend Engineer specializing in building scalable, high-performance APIs "
        "and distributed systems. Strong background in cloud infrastructure, database optimization, "
        "and DevOps practices."
    ),
    "frontend developer": (
        "Creative Frontend Developer passionate about crafting performant, accessible user interfaces. "
        "Experienced in React.js ecosystem, modern CSS, and cross-browser compatibility."
    ),
    "devops engineer": (
        "DevOps Engineer with deep expertise in CI/CD, container orchestration, and cloud infrastructure. "
        "Focused on reliability, scalability, and developer productivity."
    ),
    "default": (
        "Motivated professional with a strong technical foundation and a passion for continuous learning. "
        "Adept at collaborating in agile environments and delivering high-quality solutions."
    ),
}


def _detect_role_key(preferred_role: str) -> str:
    r = preferred_role.lower()
    if "data scientist" in r or "ml" in r or "machine learning" in r:
        return "data scientist"
    if "backend" in r or "server" in r or "api" in r:
        return "backend engineer"
    if "frontend" in r or "front end" in r or "ui" in r or "react" in r:
        return "frontend developer"
    if "devops" in r or "kubernetes" in r or "docker" in r or "cloud" in r:
        return "devops engineer"
    return "default"


def _add_heading(doc, text, level=1, color=None):
    try:
        p = doc.add_heading(text, level=level)
    except (KeyError, ValueError):
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(16 if level == 1 else 14 if level == 2 else 12)
    if color and p.runs:
        p.runs[0].font.color.rgb = RGBColor(*color)
    return p


def optimize_resume(original_path: str, missing_skills: list,
                    recommendations: list, preferred_role: str = "") -> str:
    """
    Generate a smart, role-tailored AI-enhanced resume.
    Returns the path to the saved optimized resume.
    """
    doc = docx.Document(original_path)
    role_key = _detect_role_key(preferred_role)

    # ── Page break & header ───────────────────────────────────────────────────
    doc.add_page_break()
    _add_heading(doc, "✨ AI Career Enhancement Report", level=1, color=(59, 130, 246))
    doc.add_paragraph(
        f"Tailored for: {preferred_role or 'Your Target Role'}"
    ).runs[0].italic = True

    # ── Professional Summary ──────────────────────────────────────────────────
    _add_heading(doc, "📌 Suggested Professional Summary", level=2)
    summary = SUMMARY_TEMPLATES.get(role_key, SUMMARY_TEMPLATES["default"])
    p = doc.add_paragraph(summary)
    p.runs[0].italic = True

    # ── Missing Skills ────────────────────────────────────────────────────────
    if missing_skills:
        _add_heading(doc, "⚠️ Skills to Add (Detected Gaps)", level=2)
        doc.add_paragraph(
            "The following skills appear in the target job description but were not "
            "detected in your resume. Adding them can significantly boost your match score:"
        )
        skill_para = doc.add_paragraph()
        skill_para.add_run("  •  " + "\n  •  ".join(missing_skills)).bold = True

    # ── Role-specific Bullet Points ───────────────────────────────────────────
    bullets = ROLE_BULLET_TEMPLATES.get(role_key, ROLE_BULLET_TEMPLATES["default"])
    _add_heading(doc, "🚀 Suggested Achievement Bullet Points", level=2)
    doc.add_paragraph(
        "Use these as templates for your experience section. "
        "Replace 'X%' with your real numbers:"
    )
    for bullet in bullets:
        try:
            doc.add_paragraph(bullet, style='List Bullet')
        except (KeyError, ValueError):
            doc.add_paragraph(f"• {bullet}")

    # ── Custom Recommendations ────────────────────────────────────────────────
    if recommendations:
        _add_heading(doc, "💡 Tailored Recommendations", level=2)
        for rec in recommendations:
            try:
                doc.add_paragraph(rec, style='List Bullet')
            except (KeyError, ValueError):
                doc.add_paragraph(f"• {rec}")

    # ── Keywords Section ──────────────────────────────────────────────────────
    _add_heading(doc, "🔑 ATS Keywords to Include", level=2)
    doc.add_paragraph(
        "Applicant Tracking Systems (ATS) scan for exact keywords. "
        "Make sure your resume naturally includes these:"
    )
    if missing_skills:
        kw_para = doc.add_paragraph()
        kw_para.add_run(", ".join(missing_skills)).bold = True

    # ── Save ──────────────────────────────────────────────────────────────────
    os.makedirs("uploads", exist_ok=True)
    optimized_filename = f"AI_Enhanced_{os.path.basename(original_path)}"
    optimized_path = os.path.join("uploads", optimized_filename)
    doc.save(optimized_path)
    return optimized_path
