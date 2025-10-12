# app/routes/vote.py
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import voter as models
from pydantic import BaseModel

router = APIRouter()

# Request body model
class VoteCreate(BaseModel):
    voter_id: int
    candidate_id: int

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/votes/")
def cast_vote(vote: VoteCreate, db: Session = Depends(get_db)):
    voter = db.query(models.Voter).filter(models.Voter.id == vote.voter_id).first()
    candidate = db.query(models.Candidate).filter(models.Candidate.id == vote.candidate_id).first()

    if not voter:
        raise HTTPException(status_code=404, detail="Voter not found")
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if voter.has_voted:
        raise HTTPException(status_code=400, detail="Voter has already voted")

    new_vote = models.Vote(voter_id=voter.id, candidate_id=candidate.id)
    db.add(new_vote)
    voter.has_voted = True
    db.commit()
    db.refresh(new_vote)
    return {
        "vote_id": new_vote.id,
        "voter_name": voter.name,
        "candidate_name": candidate.name
    }

@router.get("/votes/")
def list_votes(db: Session = Depends(get_db)):
    votes = db.query(models.Vote).all()
    result = []
    for vote in votes:
        result.append({
            "vote_id": vote.id,
            "voter_name": vote.voter.name if vote.voter else None,
            "candidate_name": vote.candidate.name if vote.candidate else None
        })
    return result
