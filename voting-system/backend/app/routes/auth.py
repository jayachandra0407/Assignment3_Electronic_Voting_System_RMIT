from fastapi import APIRouter, HTTPException, Depends, Request, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from app.database import get_db
from app import models
from app.utils import hash_password, verify_password, hash_answer, hash_password as hash_otp, verify_password as verify_otp, send_otp_via_email 
from app.admin import is_election_ended
from app.audit_service import AuditService
from app.password_utils import validate_password_complexity
from app.audit_service import AuditService  # ADD this import
from app.models import OneTimeCode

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

class OTPVerifySchema(BaseModel):
    email: EmailStr
    code: str

def is_password_valid(password: str) -> bool:
    if len(password) < 6:
        return False
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_number = any(c.isdigit() for c in password)
    has_symbol = any(not c.isalnum() for c in password)
    return has_upper and has_lower and has_number and has_symbol

def generate_otp_code() -> str:
    return f"{random.randint(0, 999999):06d}"


@router.post("/register")
def register(data: RegisterSchema, request: Request, db: Session = Depends(get_db)):
    """Register a new voter or candidate"""

    # Check if election has ended
    if is_election_ended(db):
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(
            status_code=403,
            detail="Election has ended. Registration is closed."
        )

    # VALIDATE PASSWORD COMPLEXITY
    is_valid, message = validate_password_complexity(data.password)
    if not is_valid:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(
            status_code=400,
            detail=f"Password does not meet complexity requirements: {message}"
        )

    # Check if email already exists
    existing_voter = db.query(models.Voter).filter_by(email=data.email).first()
    existing_candidate = db.query(models.Candidate).filter_by(email=data.email).first()

    if existing_voter or existing_candidate:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="Email already registered")

    # Validate role
    if data.role.lower() not in ['voter', 'candidate']:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="Role must be 'voter' or 'candidate'")

    # Validate password length and complexity
    if not is_password_valid(data.password):
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters and contain at least 1 uppercase letter, 1 lowercase letter, 1 number, and 1 symbol.")

    hashed = hash_password(data.password)

    hashed_answer = hash_answer(data.answer)

    if data.role.lower() == "candidate":
        if not data.symbol:
            AuditService.log_registration(db, data.email, data.role, "failure", request)
            raise HTTPException(status_code=400, detail="Candidates must provide a symbol URL")

        candidate = models.Candidate(
            name=data.name,
            email=data.email,
            password_hash=hashed,
            symbol=data.symbol
        )
        db.add(candidate)
        db.commit()
        AuditService.log_registration(db, data.email, "candidate", "success", request)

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
        AuditService.log_registration(db, data.email, "voter", "success", request)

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
def login(data: LoginSchema, request: Request, db: Session = Depends(get_db)):
    """Login for voters and candidates ONLY"""

    voter = db.query(models.Voter).filter(models.Voter.email == data.email).first()
    if voter:
        if verify_password(data.password, voter.password_hash):
            AuditService.log_login_attempt(db, data.email, "success", request)
            return {
                "message": "ok",
                "role": "voter",
                "email": voter.email,
                "name": voter.name
            }
        AuditService.log_login_attempt(db, data.email, "failure", request)
        raise HTTPException(status_code=401, detail="Invalid credentials")

    candidate = db.query(models.Candidate).filter(models.Candidate.email == data.email).first()
    if candidate:
        if verify_password(data.password, candidate.password_hash):
            AuditService.log_login_attempt(db, data.email, "success", request)
            return {
                "message": "ok",
                "role": "candidate",
                "email": candidate.email, 
                "name": candidate.name,
                "symbol": candidate.symbol
            }
        AuditService.log_login_attempt(db, data.email, "failure", request)
        raise HTTPException(status_code=401, detail="Invalid credentials")

    AuditService.log_failed_auth(db, data.email, "User not found", request)
    raise HTTPException(status_code=404, detail="User not found")

@router.post("/admin-login")
def admin_login(data: LoginSchema, request: Request, db: Session = Depends(get_db)):
    """Separate login endpoint for admin ONLY"""

    admin = db.query(models.Admin).filter(models.Admin.email == data.email).first()

    if not admin:
        AuditService.log_failed_auth(db, data.email, "Admin account not found", request)
        raise HTTPException(status_code=404, detail="Admin account not found")

    if not verify_password(data.password, admin.password_hash):
        AuditService.log_login_attempt(db, data.email, "failure", request)
        raise HTTPException(status_code=401, detail="Invalid admin credentials")

    AuditService.log_login_attempt(db, data.email, "success", request)
    return {
        "message": "ok",
        "role": "admin", 
        "email": admin.email,
        "name": "Administrator"
    }

@router.post('/generate-otp')
def generate_otp(data: LoginSchema, db: Session = Depends(get_db)):
    # Ensure user exists and password correct
    user = db.query(models.Voter).filter(models.Voter.email == data.email).first() or db.query(models.Candidate).filter(models.Candidate.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    if not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid credentials')

    code = generate_otp_code()
    expires = datetime.utcnow() + timedelta(minutes=5)
    code_hash = hash_otp(code)

    otp = OneTimeCode(email=data.email, code_hash=code_hash, expires_at=expires)
    db.add(otp)
    db.commit()

    send_otp_via_email(data.email, code)
    return {"message": "OTP sent"}

@router.post('/verify-otp')
def verify_otp_code(data: OTPVerifySchema, db: Session = Depends(get_db)):
    now = datetime.utcnow()
    otp = db.query(OneTimeCode).filter_by(email=data.email, used=False).order_by(OneTimeCode.created_at.desc()).first()
    if not otp:
        raise HTTPException(status_code=404, detail='No OTP found')
    if otp.expires_at < now:
        raise HTTPException(status_code=400, detail='OTP expired')
    if verify_otp(data.code, otp.code_hash):
        otp.used = True
        db.commit()
        return {"verified": True}
    raise HTTPException(status_code=401, detail='Invalid OTP')