from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.utils import hash_password, verify_answer 

router = APIRouter() 

@router.get("/get-recovery-question")
def get_recovery_question(role: str = Query(...), email: str = Query(...), db: Session = Depends(get_db)):
    """Get recovery question for voter or candidate by email"""
    if role == "voter":
        recovery = db.query(models.RecoveryVoter).filter_by(voter_email=email).first()
    elif role == "candidate":
        recovery = db.query(models.RecoveryCandidate).filter_by(candidate_email=email).first()
    else:
        raise HTTPException(status_code=400, detail="Invalid role")
    if not recovery:
        raise HTTPException(status_code=404, detail="No recovery question found for this email.")
    return {"question": recovery.question}

class RecoveryAnswerSchema(BaseModel):
    role: str
    email: EmailStr
    answer: str

@router.post("/verify-recovery-answer")
def verify_recovery_answer(data: RecoveryAnswerSchema, db: Session = Depends(get_db)):
    """Verify recovery answer for voter or candidate"""
    if data.role == "voter":
        recovery = db.query(models.RecoveryVoter).filter_by(voter_email=data.email).first()
    elif data.role == "candidate":
        recovery = db.query(models.RecoveryCandidate).filter_by(candidate_email=data.email).first()
    else:
        raise HTTPException(status_code=400, detail="Invalid role")
    if not recovery:
        raise HTTPException(status_code=404, detail="No recovery info found for this email.")
    if verify_answer(data.answer, recovery.answer_hash):
        return {"success": True}
    else:
        return {"success": False, "detail": "Incorrect answer."}

class PasswordResetSchema(BaseModel):
    role: str
    email: EmailStr
    new_password: str

def is_password_valid(password: str) -> bool:
    if len(password) < 6:
        return False
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_number = any(c.isdigit() for c in password)
    has_symbol = any(not c.isalnum() for c in password)
    return has_upper and has_lower and has_number and has_symbol

@router.post("/reset-password")
def reset_password(data: PasswordResetSchema, db: Session = Depends(get_db)):
    """Reset password for voter or candidate after successful recovery"""
    if not is_password_valid(data.new_password):
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters and contain at least 1 uppercase letter, 1 lowercase letter, 1 number, and 1 symbol.")
    hashed = hash_password(data.new_password)
    if data.role == "voter":
        voter = db.query(models.Voter).filter_by(email=data.email).first()
        if not voter:
            raise HTTPException(status_code=404, detail="Voter not found")
        voter.password_hash = hashed
        db.commit()
        return {"success": True, "message": "Password reset successful for voter."}
    elif data.role == "candidate":
        candidate = db.query(models.Candidate).filter_by(email=data.email).first()
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found")
        candidate.password_hash = hashed
        db.commit()
        return {"success": True, "message": "Password reset successful for candidate."}
    else:
        raise HTTPException(status_code=400, detail="Invalid role")