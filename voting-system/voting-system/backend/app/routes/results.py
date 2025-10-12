from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import SessionLocal
from app.models.voter import Candidate, Vote
from typing import List
from pydantic import BaseModel
import bcrypt

router = APIRouter(prefix="/results", tags=["Results"])

class Result(BaseModel):
    candidate_name: str
    vote_count: int

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Store the hash as a string
ACCESS_KEY_HASH = b'$2b$12$IbD/L4cO/TG7dDvFC0TnsesmHtiNnMeduEEQa7q7BI/yAr1IP5XXS' 
@router.get("/", response_model=List[Result])
def get_results(access_key: str, db: Session = Depends(get_db)):
    # Check the access key using bcrypt
    if not bcrypt.checkpw(access_key.encode(), ACCESS_KEY_HASH):
        raise HTTPException(status_code=403, detail="Invalid access key")
    results = (
        db.query(Candidate.name, func.count(Vote.id).label("vote_count"))
        .outerjoin(Vote, Vote.candidate_id == Candidate.id)
        .group_by(Candidate.id)
        .all()
    )
    return [{"candidate_name": name, "vote_count": vote_count} for name, vote_count in results]
