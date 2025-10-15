from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.utils import hash_password, verify_password, hash_answer
from app.admin import is_election_ended

router = APIRouter()

class RegisterSchema(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str
    symbol: str = ""
    question: str 
    answer: str

class LoginSchema(BaseModel):
    email: EmailStr
    password: str

def is_password_valid(password: str) -> bool:
    if len(password) < 6:
        return False
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_number = any(c.isdigit() for c in password)
    has_symbol = any(not c.isalnum() for c in password)
    return has_upper and has_lower and has_number and has_symbol

@router.post("/register")
def register(data: RegisterSchema, db: Session = Depends(get_db)):
    """Register a new voter or candidate"""
    
    # Check if election has ended
    if is_election_ended(db):
        raise HTTPException(
            status_code=403, 
            detail="Election has ended. Registration is closed."
        )
    
    # Check if email already exists
    existing_voter = db.query(models.Voter).filter_by(email=data.email).first()
    existing_candidate = db.query(models.Candidate).filter_by(email=data.email).first()
    
    if existing_voter or existing_candidate:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Validate role
    if data.role.lower() not in ['voter', 'candidate']:
        raise HTTPException(status_code=400, detail="Role must be 'voter' or 'candidate'")

    # Validate password length and complexity
    if not is_password_valid(data.password):
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters and contain at least 1 uppercase letter, 1 lowercase letter, 1 number, and 1 symbol.")

    hashed = hash_password(data.password)

    hashed_answer = hash_answer(data.answer)

    if data.role.lower() == "candidate":
        if not data.symbol:
            raise HTTPException(status_code=400, detail="Candidates must provide a symbol URL")
        
        candidate = models.Candidate(
            name=data.name, 
            email=data.email, 
            password_hash=hashed, 
            symbol=data.symbol
        )
        db.add(candidate)
        db.commit()

        # Add recovery info for candidate
        recovery_candidate = models.RecoveryCandidate(
            candidate_email=data.email,
            question=data.question,
            answer_hash=hashed_answer
        )
        db.add(recovery_candidate)
        db.commit()

        return {"message": "Candidate registered successfully", "role": "candidate"}
    else:
        voter = models.Voter(
            name=data.name, 
            email=data.email, 
            password_hash=hashed, 
            has_voted=False
        )
        db.add(voter)
        db.commit()

        # Add recovery info for voter
        recovery_voter = models.RecoveryVoter(
            voter_email=data.email,
            question=data.question,
            answer_hash=hashed_answer
        )
        db.add(recovery_voter)
        db.commit()

        return {"message": "Voter registered successfully", "role": "voter"}

@router.post("/login")
def login(data: LoginSchema, db: Session = Depends(get_db)):
    """Login for voters and candidates ONLY"""
    
    voter = db.query(models.Voter).filter(models.Voter.email == data.email).first()
    if voter:
        if verify_password(data.password, voter.password_hash):
            return {
                "message": "ok", 
                "role": "voter", 
                "email": voter.email, 
                "name": voter.name
            }
        raise HTTPException(status_code=401, detail="Invalid credentials")

    candidate = db.query(models.Candidate).filter(models.Candidate.email == data.email).first()
    if candidate:
        if verify_password(data.password, candidate.password_hash):
            return {
                "message": "ok", 
                "role": "candidate", 
                "email": candidate.email, 
                "name": candidate.name, 
                "symbol": candidate.symbol
            }
        raise HTTPException(status_code=401, detail="Invalid credentials")

    raise HTTPException(status_code=404, detail="User not found")

@router.post("/admin-login")
def admin_login(data: LoginSchema, db: Session = Depends(get_db)):
    """Separate login endpoint for admin ONLY"""
    
    admin = db.query(models.Admin).filter(models.Admin.email == data.email).first()
    
    if not admin:
        raise HTTPException(status_code=404, detail="Admin account not found")
    
    if not verify_password(data.password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Invalid admin credentials")
    
    return {
        "message": "ok", 
        "role": "admin", 
        "email": admin.email,
        "name": "Administrator"
    }