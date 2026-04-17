# 🚀 AI Career Assistant & Job Recommendation System

An industry-ready, AI-powered career platform that transforms the job search from a manual task into an automated, intelligent process. This system doesn't just find jobs; it acts as a personal career coach, learning your preferences and helping you bridge your skill gaps.

---

## 🌟 Key Features

### 1. 🧠 Multi-Dimensional Weighted Scoring
Replaces basic keyword matching with a sophisticated scoring engine:
- **50% Skill Match**: Semantic similarity between resume and job description.
- **20% Role Fit**: Checks if the job title matches your career trajectory.
- **20% Experience Level**: Detects seniority requirements (Junior, Senior, 5+ yrs).
- **10% Location**: Prioritizes jobs in your preferred area or remote roles.

### 2. 🤖 Autonomous AI Agent (`agent.py`)
A background intelligence engine that:
- **Self-Corrects**: Mutates search queries if no jobs are found.
- **Auto-Notifies**: Alerts you via "Smart Notifications" for match scores ≥ 80%.
- **Learns**: Boosts or penalties scores based on your bookmarks and ignores.
- **Auto-Saves**: Automatically populates your "Manage Jobs" list with promising leads.

### 3. 🎓 AI Career Coach
- **Skill Gap Tracking**: Analyzes every job you view to see which skills are trending in the market but missing from your resume.
- **Personalized Roadmap**: Suggests specific courses (Coursera, Udemy, etc.) for your top 3 missing skills.
- **Adaptive Advice**: Provides different coaching strategies based on your average match score.

### 4. 📊 Advanced Analytics Dashboard
- **Score Radar**: Visualizes where you are strongest (Skills/Exp/Role).
- **Market Demand**: Bar charts showing the most requested skills in your target field.
- **Interaction History**: Tracks your career progress over time.

### 5. 📄 Smart Resume Optimizer
- Generates tailored resumes based on specific job descriptions.
- Adds ATS-friendly keyword sections and professional summaries automatically.

---

## 🛠️ Technology Stack
- **Frontend**: Streamlit (Premium Glassmorphism Dark Theme)
- **Analytics**: Plotly & Pandas
- **Backend Logic**: Python 3.10+
- **NLP**: Sentence-Transformers (Semantic Embeddings)
- **Database**: SQLite with SQLAlchemy ORM
- **Automation**: Custom Agentic Pipeline

---

## 📂 Project Structure
```text
├── app.py                  # Main Dashboard UI (Streamlit)
├── agent.py                # AI Intelligence Engine
├── database.py             # SQLAlchemy Schema & DB Init
├── migrate_db.py           # Database Migration Utility
├── requirements.txt        # Project Dependencies
├── modules/
│   ├── scorer.py           # Weighted Scoring & Skill Extraction
│   ├── career_coach.py     # Skill Gap Analysis & Advice
│   ├── personalization.py  # User Preference Learning
│   ├── job_fetcher.py      # Live API Integration (RapidAPI)
│   ├── resume_parser.py    # DOCX/PDF Extraction
│   └── resume_optimizer.py # ATS Tailoring Logic
└── uploads/                # User Resumes Storage
```

---

## 🚦 Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Environment Variables
Create a `.env` file in the root directory:
```env
RAPID_JOB_API_KEY=your_key_here
```

### 3. Run the Application
```bash
streamlit run app.py
```

### 4. Run the AI Agent (Optional Background Process)
While the UI has a button to run the agent, you can run it as a standalone background worker:
```bash
python agent.py
```

---

## 📈 Future Roadmap
- ☁️ **Cloud Integration**: Move from SQLite to PostgreSQL.
- 📬 **Email Alerts**: Send weekly "High Match" digests automatically.
- 🤝 **Interview Prep**: Integrated AI Mock Interviewer based on job descriptions.

---

**Developed with ❤️ for Modern Career Growth.**
