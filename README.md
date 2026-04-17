# AI Career Recommendation & Job Matching System

An AI-powered system that helps users find suitable jobs based on their resume, skills, and preferred location. It provides match scores, skill gap analysis, resume improvement, and automated job tracking using an AI agent.

## 🚀 Getting Started

### 1. Installation

Install all required dependencies:
```bash
pip install -r requirements.txt
```

### 2. Set Up API Key

1.  Create a `.env` file based on `.env.template`.
2.  Add your **RapidAPI JSearch** key:
    ```env
    RAPID_JOB_API_KEY=your_key_here
    ```

### 3. Run the Application

#### **Frontend (Streamlit)**
```bash
streamlit run app.py
```

#### **Backend (FastAPI)** - Optional for API access
```bash
uvicorn backend:app --reload
```

#### **AI Agent (Background Job Tracking)**
```bash
python agent.py
```

## 🎯 Features Implemented

-   **Resume Parsing:** Supports PDF and DOCX formats.
-   **Real-time Job Fetching:** Using RapidAPI JSearch.
-   **AI Match Scoring:** Powered by `sentence-transformers` (NLP).
-   **Job Persistence:** SQLite database via SQLAlchemy.
-   **Automated Tracking:** Background AI agent for continuous job matching.

## 📁 Project Structure

-   `app.py`: Streamlit frontend.
-   `agent.py`: Background job fetcher and scorer.
-   `backend.py`: FastAPI backend.
-   `database.py`: Database models and connection logic.
-   `modules/`:
    -   `resume_parser.py`: Text extraction logic.
    -   `job_fetcher.py`: API integration for jobs.
    -   `scorer.py`: Scoring engine.
-   `requirements.txt`: Project dependencies.
