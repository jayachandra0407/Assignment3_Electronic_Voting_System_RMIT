from fastapi import APIRouter, HTTPException, Depends, Request, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from app.database import get_db
from app import models
from app.utils import hash_password, verify_password, hash_answer, send_otp_via_email
from app.admin import is_election_ended
from app.audit_service import AuditService
from app.password_utils import validate_password_complexity  # ✅ USE THIS ONE ONLY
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

class RegistrationOTPRequest(BaseModel):
    email: EmailStr

class RegistrationOTPVerify(BaseModel):
    email: EmailStr
    code: str
    registration_data: dict

def generate_otp_code() -> str:
    return f"{random.randint(0, 999999):06d}"

# ============ NEW: REGISTRATION WITH OTP ============

@router.post("/request-registration-otp")
def request_registration_otp(data: RegistrationOTPRequest, request: Request, db: Session = Depends(get_db)):
    """
    Step 1 of Registration: Send OTP to email before allowing registration
    """
    # Check if email already exists
    existing_voter = db.query(models.Voter).filter_by(email=data.email).first()
    existing_candidate = db.query(models.Candidate).filter_by(email=data.email).first()
    
    if existing_voter or existing_candidate:
        AuditService.log_event(
            db=db,
            action_type="registration_otp_request",
            action_details=f"Failed - Email already registered: {data.email}",
            user_email=data.email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Generate and send OTP
    code = generate_otp_code()
    expires = datetime.utcnow() + timedelta(minutes=5)
    code_hash = hash_password(code)
    
    # Delete any previous OTPs for this email
    db.query(OneTimeCode).filter_by(email=data.email, used=False).delete()
    
    otp = OneTimeCode(
        email=data.email,
        code_hash=code_hash,
        expires_at=expires
    )
    db.add(otp)
    db.commit()
    
    # Send OTP via email
    send_otp_via_email(data.email, code)
    
    AuditService.log_event(
        db=db,
        action_type="registration_otp_request",
        action_details=f"OTP sent to {data.email}",
        user_email=data.email,
        status="success",
        request=request
    )
    
    return {"message": "OTP sent to email", "expires_in_minutes": 5}


@router.post("/register")
def register(data: RegisterSchema, otp_code: str, request: Request, db: Session = Depends(get_db)):
    """
    Step 2 of Registration: Verify OTP and create account
    """
    # Check if election has ended
    if is_election_ended(db):
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(
            status_code=403,
            detail="Election has ended. Registration is closed."
        )

    # ✅ VALIDATE PASSWORD COMPLEXITY (12+ chars)
    is_valid, message = validate_password_complexity(data.password)
    if not is_valid:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(
            status_code=400,
            detail=f"Password does not meet complexity requirements: {message}"
        )

    # ✅ VERIFY OTP BEFORE REGISTRATION
    now = datetime.utcnow()
    otp = db.query(OneTimeCode).filter_by(
        email=data.email, 
        used=False
    ).order_by(OneTimeCode.created_at.desc()).first()
    
    if not otp:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="No OTP found. Please request OTP first.")
    
    if otp.expires_at < now:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="OTP expired. Please request a new one.")
    
    if not verify_password(otp_code, otp.code_hash):
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    # Mark OTP as used
    otp.used = True
    db.commit()

    # Check if email already exists (double check)
    existing_voter = db.query(models.Voter).filter_by(email=data.email).first()
    existing_candidate = db.query(models.Candidate).filter_by(email=data.email).first()

    if existing_voter or existing_candidate:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="Email already registered")

    # Validate role
    if data.role.lower() not in ['voter', 'candidate']:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="Role must be 'voter' or 'candidate'")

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


# ============ LOGIN WITH MANDATORY OTP ============

@router.post('/generate-otp')
def generate_otp(data: LoginSchema, request: Request, db: Session = Depends(get_db)):
    """
    Step 1 of Login: Verify credentials and send OTP
    """
    # Ensure user exists and password correct
    user = db.query(models.Voter).filter(models.Voter.email == data.email).first() or \
           db.query(models.Candidate).filter(models.Candidate.email == data.email).first()
    
    if not user:
        AuditService.log_failed_auth(db, data.email, "User not found", request)
        raise HTTPException(status_code=404, detail='User not found')
    
    if not verify_password(data.password, user.password_hash):
        AuditService.log_login_attempt(db, data.email, "failure", request)
        raise HTTPException(status_code=401, detail='Invalid credentials')

    # Generate OTP
    code = generate_otp_code()
    expires = datetime.utcnow() + timedelta(minutes=5)
    code_hash = hash_password(code)

    # Delete old OTPs
    db.query(OneTimeCode).filter_by(email=data.email, used=False).delete()

    otp = OneTimeCode(email=data.email, code_hash=code_hash, expires_at=expires)
    db.add(otp)
    db.commit()

    send_otp_via_email(data.email, code)
    
    AuditService.log_event(
        db=db,
        action_type="login_otp_sent",
        action_details=f"OTP sent for login",
        user_email=data.email,
        status="success",
        request=request
    )
    
    return {"message": "OTP sent"}


@router.post('/verify-otp')
def verify_otp_code(data: OTPVerifySchema, request: Request, db: Session = Depends(get_db)):
    """
    Step 2 of Login: Verify OTP and return user info
    """
    now = datetime.utcnow()
    otp = db.query(OneTimeCode).filter_by(
        email=data.email, 
        used=False
    ).order_by(OneTimeCode.created_at.desc()).first()
    
    if not otp:
        AuditService.log_failed_auth(db, data.email, "No OTP found", request)
        raise HTTPException(status_code=404, detail='No OTP found')
    
    if otp.expires_at < now:
        AuditService.log_failed_auth(db, data.email, "OTP expired", request)
        raise HTTPException(status_code=400, detail='OTP expired')
    
    if not verify_password(data.code, otp.code_hash):
        AuditService.log_failed_auth(db, data.email, "Invalid OTP", request)
        raise HTTPException(status_code=401, detail='Invalid OTP')
    
    # Mark OTP as used
    otp.used = True
    db.commit()
    
    # Get user details
    voter = db.query(models.Voter).filter(models.Voter.email == data.email).first()
    if voter:
        AuditService.log_login_attempt(db, data.email, "success", request)
        return {
            "verified": True,
            "role": "voter",
            "email": voter.email,
            "name": voter.name
        }
    
    candidate = db.query(models.Candidate).filter(models.Candidate.email == data.email).first()
    if candidate:
        AuditService.log_login_attempt(db, data.email, "success", request)
        return {
            "verified": True,
            "role": "candidate",
            "email": candidate.email,
            "name": candidate.name,
            "symbol": candidate.symbol
        }
    
    AuditService.log_failed_auth(db, data.email, "User not found after OTP", request)
    raise HTTPException(status_code=404, detail='User not found')


# ============ ADMIN LOGIN (NO OTP REQUIRED) ============

@router.post("/admin-login")
def admin_login(data: LoginSchema, request: Request, db: Session = Depends(get_db)):
    """
    Separate login endpoint for admin ONLY (no OTP for simplicity)
    """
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