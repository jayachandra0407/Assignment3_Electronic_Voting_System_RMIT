from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.voter import Voter 
from pydantic import BaseModel

router = APIRouter()

# ---------------------------
# Database session dependency
# ---------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------------------
# Request model
# ---------------------------
class VoterCreate(BaseModel):
    name: str
    email: str

# ---------------------------
# Routes
# ---------------------------

@router.post("/voters/")
def create_voter(voter: VoterCreate, db: Session = Depends(get_db)):
    """Create a new voter (unique email)."""
    existing_voter = db.query(Voter).filter(Voter.email == voter.email).first()
    if existing_voter:
        raise HTTPException(status_code=400, detail="Voter already exists")
    
    new_voter = Voter(name=voter.name, email=voter.email)
    db.add(new_voter)
    db.commit()
    db.refresh(new_voter)
    return new_voter


@router.get("/voters/")
def list_voters(db: Session = Depends(get_db)):
    """List all voters."""
    voters = db.query(Voter).all()
    return voters
