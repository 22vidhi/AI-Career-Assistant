from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, init_db, Job, UserProfile
from modules.resume_parser import parse_resume, extract_skills
from modules.job_fetcher import fetch_jobs
from modules.scorer import calculate_match_score, calculate_skill_gap
from pydantic import BaseModel
import shutil
import os
from typing import List

app = FastAPI(title="Career AI Recommendation & Job Matching System")

@app.on_event("startup")
def startup():
    init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class JobSearch(BaseModel):
    query: str
    location: str

class JobScore(BaseModel):
    id: int
    score: float

@app.post("/upload_resume/")
async def upload_resume(file: UploadFile = File(...)):
    if not os.path.exists("uploads"):
        os.makedirs("uploads")
    
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        text = parse_resume(file_path)
        return {"filename": file.filename, "text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/find_jobs/")
async def find_jobs(search: JobSearch, db: Session = Depends(get_db)):
 
    jobs_data = fetch_jobs(search.query, search.location)
    
    results = []
    for item in jobs_data:
        existing_job = db.query(Job).filter(Job.job_id == item.get("job_id")).first()
        if not existing_job:
            new_job = Job(
                job_id=item.get("job_id"),
                title=item.get("job_title"),
                company=item.get("employer_name"),
                location=item.get("job_location"),
                description=item.get("job_description"),
                status="found"
            )
            db.add(new_job)
            db.commit()
            results.append(new_job)
        else:
            results.append(existing_job)
                        
    return {"jobs": results}

@app.get("/jobs/", response_model=List[dict])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).all()
    return [{"id": j.id, "title": j.title, "company": j.company, "location": j.location, "score": j.match_score, "status": j.status} for j in jobs]
