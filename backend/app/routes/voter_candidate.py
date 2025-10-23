from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Voter, Candidate, Result

router = APIRouter()

# Get all candidates (for voting page)
@router.get("/candidates")
def get_candidates(db: Session = Depends(get_db)):
    """Return all candidates with their details"""
    candidates = db.query(Candidate).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "symbol": c.symbol,
            "email": c.email
        }
        for c in candidates
    ]

# Voter dashboard
@router.get("/voter/dashboard/{email}")
def voter_dashboard(email: str, db: Session = Depends(get_db)):
    voter = db.query(Voter).filter(Voter.email == email).first()
    if not voter:
        raise HTTPException(status_code=404, detail="Voter not found")
    return {
        "name": voter.name,
        "email": voter.email,
        "has_voted": voter.has_voted,
        "actions": ["vote", "view_results"]
    }

# Candidate dashboard
@router.get("/candidate/dashboard/{email}")
def candidate_dashboard(email: str, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.email == email).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return {
        "name": candidate.name,
        "email": candidate.email,
        "symbol": candidate.symbol,
        "has_voted": candidate.has_voted,
        "message": "Thanks for participating as a candidate! May the best candidate win! 🎉",
        "actions": ["vote", "view_results"]
    }