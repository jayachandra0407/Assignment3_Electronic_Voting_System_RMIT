# app/routes/candidate.py
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import voter as models
from pydantic import BaseModel

router = APIRouter()

# Pydantic model for request body
class CandidateCreate(BaseModel):
    name: str

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/candidates/")
def create_candidate(candidate: CandidateCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Candidate).filter(models.Candidate.name == candidate.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Candidate already exists")
    new_candidate = models.Candidate(name=candidate.name)
    db.add(new_candidate)
    db.commit()
    db.refresh(new_candidate)
    return new_candidate

@router.get("/candidates/")
def list_candidates(db: Session = Depends(get_db)):
    return db.query(models.Candidate).all()
