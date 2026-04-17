# AI Career Recommendation & Job Matching System

## 🚀 Project Overview

An AI-powered system that helps users find suitable jobs based on their
resume, skills, and preferred location. It provides match scores, skill
gap analysis, resume improvement, and automated job tracking using an AI
agent.

------------------------------------------------------------------------

## 🎯 Features

-   Resume Upload & Parsing (PDF/DOCX)
-   Real-time Job Fetching (RapidAPI)
-   Location-based Job Filtering
-   AI Job Match Scoring (NLP)
-   Missing Skills Detection
-   Resume Optimization (DOCX Download)
-   Save Jobs (Bookmark System)
-   Human-in-the-Loop Feedback
-   AI Agent Automation (Auto Job Tracking)

------------------------------------------------------------------------

## ⚙️ Workflow

1.  User enters profile details (role, location)
2.  Uploads resume
3.  System extracts resume data
4.  Fetches real-time jobs via API
5.  Filters jobs by location
6.  AI calculates match score
7.  Displays Apply/Skip decision
8.  Shows missing skills
9.  User can save jobs
10. Generates improved resume
11. User gives feedback
12. AI Agent runs automatically to track new jobs

------------------------------------------------------------------------

## 🧠 AI Components

-   Resume Parsing using NLP
-   Job Matching using Sentence Transformers
-   Cosine Similarity Scoring
-   Skill Gap Analysis
-   Feedback-based Improvement

------------------------------------------------------------------------

## 🤖 AI Agent Automation

-   Runs every few hours
-   Fetches new jobs
-   Scores and filters jobs (≥75%)
-   Stores new jobs
-   Avoids duplicates
-   Updates dashboard automatically

------------------------------------------------------------------------

## 🧰 Tech Stack

-   Frontend: Streamlit
-   Backend: FastAPI
-   Database: SQLite / PostgreSQL
-   AI/NLP: sentence-transformers, spaCy
-   APIs: RapidAPI (Job Search)
-   Resume Tools: pdfplumber, python-docx

------------------------------------------------------------------------

## 📁 Project Structure

    career_ai_project/
    │
    ├── app.py
    ├── agent.py
    ├── backend.py
    │
    ├── modules/
    │   ├── resume_parser.py
    │   ├── job_fetcher.py
    │   ├── scorer.py
    │   ├── tracker.py
    │   └── feedback.py
    │
    ├── database.py
    ├── requirements.txt

------------------------------------------------------------------------

## 📊 Output Example

-   Data Scientist → 84% ✅ APPLY
-   ML Engineer → 78% ✅ APPLY
-   Data Analyst → 62% ❌ SKIP

------------------------------------------------------------------------

## 🎯 Conclusion

This project demonstrates a real-world AI system combining NLP, APIs,
automation, and user feedback to build an intelligent career assistant
platform.

------------------------------------------------------------------------

## 💡 Future Improvements

-   Multi-user login system
-   Email notifications
-   AI chatbot assistant
-   Advanced analytics dashboard
