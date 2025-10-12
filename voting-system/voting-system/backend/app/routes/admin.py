# app/routes/admin.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import voter as models

router = APIRouter()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----- Admin Endpoints -----

# Get all voters
@router.get("/voters/")
def get_all_voters(db: Session = Depends(get_db)):
    return db.query(models.Voter).all()

# Get all candidates
@router.get("/candidates/")
def get_all_candidates(db: Session = Depends(get_db)):
    return db.query(models.Candidate).all()

# Get all votes
@router.get("/votes/")
def get_all_votes(db: Session = Depends(get_db)):
    votes = db.query(models.Vote).all()
    result = []
    for vote in votes:
        result.append({
            "vote_id": vote.id,
            "voter_name": vote.voter.name if vote.voter else None,
            "candidate_name": vote.candidate.name if vote.candidate else None
        })
    return result

# Optionally, create a candidate manually (admin-only)
@router.post("/candidates/")
def create_candidate(name: str, db: Session = Depends(get_db)):
    existing = db.query(models.Candidate).filter(models.Candidate.name == name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Candidate already exists")
    new_candidate = models.Candidate(name=name)
    db.add(new_candidate)
    db.commit()
    db.refresh(new_candidate)
    return new_candidate
