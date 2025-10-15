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

@router.post("/reset-password")
def reset_password(data: PasswordResetSchema, db: Session = Depends(get_db)):
    """Reset password for voter or candidate after successful recovery"""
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