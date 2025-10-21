from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.utils import hash_password, verify_password
from app.admin import is_election_ended
from app.audit_service import AuditService
from app.password_utils import validate_password_complexity

router = APIRouter()

class RegisterSchema(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str
    symbol: str = ""

class LoginSchema(BaseModel):
    email: EmailStr
    password: str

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

    hashed = hash_password(data.password)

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