from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, EmailStr, validator
from sqlalchemy.orm import Session
from database import get_db
from models import Voter, Vote, Candidate

# import models
from utils import hash_password, verify_password
from admin import is_election_ended
from audit_service import AuditService
from security.auth_service import AuthenticationService
from security.credential_manager import CredentialManager

router = APIRouter()

# Schema definitions
class RegisterSchema(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str
    symbol: str = None  # Optional for candidates
    
    @validator('password')
    def validate_password(cls, v):
        from security.credential_manager import CredentialManager
        credential_manager = CredentialManager()
        is_valid, message = credential_manager.validate_password_strength(v)
        if not is_valid:
            raise ValueError(message)
        return v
    
    @validator('role')
    def validate_role(cls, v):
        if v not in ['voter', 'candidate']:
            raise ValueError('Role must be either "voter" or "candidate"')
        return v
    
    @validator('symbol')
    def validate_symbol(cls, v, values):
        if 'role' in values and values['role'] == 'candidate' and not v:
            raise ValueError('Candidates must provide a symbol')
        return v

class LoginSchema(BaseModel):
    email: EmailStr
    password: str

class ChangePasswordSchema(BaseModel):
    email: str
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        from security.credential_manager import CredentialManager
        credential_manager = CredentialManager()
        is_valid, message = credential_manager.validate_password_strength(v)
        if not is_valid:
            raise ValueError(message)
        return v

class TokenResponse(BaseModel):
    success: bool
    token: str
    user: dict
    message: str

@router.post("/register")
def register(data: RegisterSchema, request: Request, db: Session = Depends(get_db)):
    """Register a new voter or candidate with secure credential validation"""
    # Check if election has ended
    if is_election_ended(db):
        AuditService.log_registration(db, data.email, data.role, "failure", request, "Election ended")
        raise HTTPException(
            status_code=403,
            detail="Election has ended. Registration is closed."
        )

    # Check for default credentials
    credential_manager = CredentialManager()
    if credential_manager.is_default_credential(data.email, data.password):
        AuditService.log_registration(db, data.email, data.role, "failure", request, "Default credentials not allowed")
        raise HTTPException(
            status_code=400,
            detail="Default credentials are not allowed. Please choose a stronger password."
        )

    # Check if email already exists
    existing_voter = db.query(Voter).filter_by(email=data.email).first()
    existing_candidate = db.query(Candidate).filter_by(email=data.email).first()

    if existing_voter or existing_candidate:
        AuditService.log_registration(db, data.email, data.role, "failure", request)
        raise HTTPException(status_code=400, detail="Email already registered")
    # Password validation is handled by Pydantic validator - use your existing hash_password
    hashed = hash_password(data.password)

    if data.role == "candidate":
        if not data.symbol:
            AuditService.log_registration(db, data.email, data.role, "failure", request, "Missing symbol")
            raise HTTPException(status_code=400, detail="Candidates must provide a symbol URL")

        candidate = Candidate(
            name=data.name,
            email=data.email,
            password_hash=hashed,
            symbol=data.symbol,
            requires_password_change=False  # New users don't need immediate change
        )
        db.add(candidate)
        db.commit()
        AuditService.log_registration(db, data.email, "candidate", "success", request)
        
        # Return success without JWT token
        return {
            "message": "Candidate registered successfully", 
            "role": "candidate",
            "user": {
                "user_id": str(candidate.id),
                "email": data.email,
                "name": data.name,
                "role": "candidate",
                "symbol": data.symbol
            }
        }
    else:
        voter = Voter(
            name=data.name, 
            email=data.email,
            password_hash=hashed,
            has_voted=False,
            requires_password_change=False  # New users don't need immediate change
        )
        db.add(voter)
        db.commit()
        AuditService.log_registration(db, data.email, "voter", "success", request)
        
        # Return success without JWT token
        return {
            "message": "Voter registered successfully",
            "role": "voter",
            "user": {
                "user_id": str(voter.id),
                "email": data.email,
                "name": data.name,
                "role": "voter"
            }
        }

@router.post("/login", response_model=TokenResponse)
def login(data: LoginSchema, request: Request, db: Session = Depends(get_db)):
    """Secure login for voters and candidates with brute-force protection"""
    
    auth_service = AuthenticationService(db)
    success, message, action = auth_service.authenticate_user(
        data.email, data.password, "voter"  # Will check both voter and candidate
    )

    if not success:
        raise HTTPException(status_code=401, detail=message)

    # Get user details based on type
    user = auth_service._get_user_by_type(data.email, "voter")  # Try voter first
    user_type = "voter"
    if not user:
        user = auth_service._get_user_by_type(data.email, "candidate")  # Try candidate
        user_type = "candidate"
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if action == "change_password":
        return TokenResponse(
            success=False,
            token="",
            user={},
            message="Password change required"
        )

    # Return user details based on role without JWT token
    if hasattr(user, 'symbol'):  # Candidate
        return TokenResponse(
            success=True,
            token="",  # Empty token since no JWT
            user={
                "user_id": str(user.id),
                "email": user.email,
                "name": user.name,
                "role": "candidate",
                "symbol": user.symbol
            },
            message="Login successful"
        )
    else:  # Voter
        return TokenResponse(
            success=True,
            token="",  # Empty token since no JWT
            user={
                "user_id": str(user.id),
                "email": user.email,
                "name": user.name,
                "role": "voter"
            },
            message="Login successful"
        )

@router.post("/admin-login", response_model=TokenResponse)
def admin_login(data: LoginSchema, request: Request, db: Session = Depends(get_db)):
    """Secure login for admin with brute-force protection"""

    auth_service = AuthenticationService(db)
    success, message, action = auth_service.authenticate_user(
        data.email, data.password, "admin"
    )

    if not success:
        raise HTTPException(status_code=401, detail=message)

    admin = auth_service._get_user_by_type(data.email, "admin")
    if not admin:
        raise HTTPException(status_code=404, detail="Admin account not found")

    if action == "change_password":
        return TokenResponse(
            success=False,
            token="",
            user={},
            message="Password change required"
        )

    # Return admin details without JWT token
    return TokenResponse(
        success=True,
        token="",  # Empty token since no JWT
        user={
            "user_id": str(admin.id),
            "email": admin.email,
            "name": "Administrator",
            "role": "admin"
        },
        message="Admin login successful"
    )

# Remove the /me endpoint since it depends on JWT
# @router.get("/me")
# async def get_current_user_info(user: dict = Depends(get_current_user)):
#     """
#     Get current user information from valid token
#     """
#     return {
#         "success": True,
#         "user": user
#     }

@router.post("/change-password")
def change_password(data: ChangePasswordSchema, request: Request, db: Session = Depends(get_db)):
    """Change password with security validation"""
    
    # This would typically require the user to be authenticated
    # For now, we'll assume the email is passed in session or token
    # You'll need to implement proper session management
    
    raise HTTPException(
        status_code=501,
        detail="Password change endpoint requires session management implementation"
    )

@router.get("/password-requirements")
def get_password_requirements():
    """Endpoint to get password requirements for frontend validation"""
    credential_manager = CredentialManager()
    return {
        "min_length": credential_manager.min_length,
        "requirements": [
            f"Minimum {credential_manager.min_length} characters",
            "At least one lowercase letter",
            "At least one uppercase letter", 
            "At least one digit",
            "At least one special character",
            "Minimum entropy score"
        ],
        "blacklisted_patterns": [
            "Default credentials (admin/admin, etc.)",
            "Common weak passwords"
        ]
    }