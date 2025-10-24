from fastapi import APIRouter, HTTPException, Depends, Request, Header
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import Admin
from app.utils import verify_password
from app.audit_service import AuditService
from cryptography.fernet import Fernet
import hashlib
import base64

router = APIRouter()

class ECLoginSchema(BaseModel):
    email: EmailStr
    password: str

class KeyUploadSchema(BaseModel):
    private_key: str

def get_ec_credentials(
    x_ec_email: str = Header(None),
    x_ec_password: str = Header(None)
):
    """Extract and validate EC credentials from headers"""
    if not x_ec_email or not x_ec_password:
        raise HTTPException(status_code=401, detail="EC authentication required")
    
    try:
        # Decode password from base64
        ec_password = base64.b64decode(x_ec_password).decode('utf-8')
        return x_ec_email, ec_password
    except:
        raise HTTPException(status_code=401, detail="Invalid EC credentials")

def encrypt_key_with_password(key_content: str, password: str) -> str:
    """Encrypt private key using EC's password"""
    # Derive encryption key from password
    key_bytes = hashlib.sha256(password.encode()).digest()
    fernet = Fernet(base64.urlsafe_b64encode(key_bytes))
    
    # Encrypt the private key
    encrypted = fernet.encrypt(key_content.encode())
    return base64.b64encode(encrypted).decode()

def decrypt_key_with_password(encrypted_key: str, password: str) -> str:
    """Decrypt private key using EC's password"""
    try:
        # Derive decryption key from password
        key_bytes = hashlib.sha256(password.encode()).digest()
        fernet = Fernet(base64.urlsafe_b64encode(key_bytes))
        
        # Decrypt the private key
        encrypted_bytes = base64.b64decode(encrypted_key)
        decrypted = fernet.decrypt(encrypted_bytes)
        return decrypted.decode()
    except Exception as e:
        raise ValueError(f"Decryption failed. Check your EC password: {str(e)}")

@router.post("/login")
def ec_login(data: ECLoginSchema, request: Request, db: Session = Depends(get_db)):
    """
    EC Login - Authenticate Election Commissioner
    """
    # Look for EC account specifically
    ec = db.query(Admin).filter(
        Admin.email == data.email,
        Admin.role == 'ec'
    ).first()
    
    if not ec:
        AuditService.log_event(
            db=db,
            action_type="ec_login_attempt",
            action_details=f"Failed - EC account not found: {data.email}",
            user_email=data.email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=404, detail="EC account not found")
    
    if not verify_password(data.password, ec.password_hash):
        AuditService.log_event(
            db=db,
            action_type="ec_login_attempt",
            action_details="Failed - Invalid password",
            user_email=data.email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=401, detail="Invalid EC credentials")
    
    AuditService.log_event(
        db=db,
        action_type="ec_login_attempt",
        action_details="EC login successful",
        user_email=data.email,
        status="success",
        request=request
    )
    
    return {
        "message": "EC authentication successful",
        "email": ec.email
    }

@router.get("/key-status")
def get_key_status(
    request: Request,
    db: Session = Depends(get_db),
    ec_creds: tuple = Depends(get_ec_credentials)
):
    """Get status of uploaded keys"""
    ec_email, ec_password = ec_creds
    
    # Verify EC is authenticated
    ec = db.query(Admin).filter(
        Admin.email == ec_email,
        Admin.role == 'ec'
    ).first()
    
    if not ec or not verify_password(ec_password, ec.password_hash):
        raise HTTPException(status_code=401, detail="Invalid EC credentials")
    
    # Get keys from ANY admin record (EC stores them for admin to use)
    admin = db.query(Admin).filter(Admin.role == 'admin').first()
    
    AuditService.log_event(
        db=db,
        action_type="ec_view_key_status",
        action_details="EC viewed key status",
        user_email=ec_email,
        status="success",
        request=request
    )
    
    return {
        "signature_key_uploaded": bool(admin.encrypted_signature_key) if admin else False,
        "encryption_key_uploaded": bool(admin.encrypted_encryption_key) if admin else False,
        "keys_updated_at": admin.keys_updated_at.isoformat() if (admin and admin.keys_updated_at) else None,
        "ec_email": admin.ec_email if admin else None
    }

@router.post("/upload-signature-key")
def upload_signature_key(
    data: KeyUploadSchema,
    request: Request,
    db: Session = Depends(get_db),
    ec_creds: tuple = Depends(get_ec_credentials)
):
    """Upload and encrypt digital signature private key"""
    ec_email, ec_password = ec_creds
    
    # Verify EC is authenticated
    ec = db.query(Admin).filter(
        Admin.email == ec_email,
        Admin.role == 'ec'
    ).first()
    
    if not ec or not verify_password(ec_password, ec.password_hash):
        raise HTTPException(status_code=401, detail="Invalid EC credentials")
    
    # Validate key format
    key_content = data.private_key.strip()
    if not key_content or "PRIVATE KEY" not in key_content:
        raise HTTPException(status_code=400, detail="Invalid private key format")
    
    try:
        # Encrypt the key with EC's password
        encrypted_key = encrypt_key_with_password(key_content, ec_password)
        
        # Store in ADMIN record (not EC record)
        admin = db.query(Admin).filter(Admin.role == 'admin').first()
        if not admin:
            raise HTTPException(status_code=404, detail="Admin account not found")
        
        admin.encrypted_signature_key = encrypted_key
        admin.ec_email = ec_email
        admin.keys_updated_at = datetime.utcnow()
        
        db.commit()
        
        AuditService.log_event(
            db=db,
            action_type="ec_upload_signature_key",
            action_details="Digital signature key uploaded and encrypted",
            user_email=ec_email,
            status="success",
            request=request
        )
        
        return {
            "message": "Signature key uploaded and encrypted successfully",
            "uploaded_at": admin.keys_updated_at.isoformat()
        }
    except Exception as e:
        AuditService.log_event(
            db=db,
            action_type="ec_upload_signature_key",
            action_details=f"Failed - {str(e)}",
            user_email=ec_email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=500, detail=f"Failed to upload key: {str(e)}")

@router.post("/upload-encryption-key")
def upload_encryption_key(
    data: KeyUploadSchema,
    request: Request,
    db: Session = Depends(get_db),
    ec_creds: tuple = Depends(get_ec_credentials)
):
    """Upload and encrypt vote encryption private key"""
    ec_email, ec_password = ec_creds
    
    # Verify EC is authenticated
    ec = db.query(Admin).filter(
        Admin.email == ec_email,
        Admin.role == 'ec'
    ).first()
    
    if not ec or not verify_password(ec_password, ec.password_hash):
        raise HTTPException(status_code=401, detail="Invalid EC credentials")
    
    # Validate key format
    key_content = data.private_key.strip()
    if not key_content or "PRIVATE KEY" not in key_content:
        raise HTTPException(status_code=400, detail="Invalid private key format")
    
    try:
        # Encrypt the key with EC's password
        encrypted_key = encrypt_key_with_password(key_content, ec_password)
        
        # Store in ADMIN record
        admin = db.query(Admin).filter(Admin.role == 'admin').first()
        if not admin:
            raise HTTPException(status_code=404, detail="Admin account not found")
        
        admin.encrypted_encryption_key = encrypted_key
        admin.ec_email = ec_email
        admin.keys_updated_at = datetime.utcnow()
        
        db.commit()
        
        AuditService.log_event(
            db=db,
            action_type="ec_upload_encryption_key",
            action_details="Vote encryption key uploaded and encrypted",
            user_email=ec_email,
            status="success",
            request=request
        )
        
        return {
            "message": "Encryption key uploaded and encrypted successfully",
            "uploaded_at": admin.keys_updated_at.isoformat()
        }
    except Exception as e:
        AuditService.log_event(
            db=db,
            action_type="ec_upload_encryption_key",
            action_details=f"Failed - {str(e)}",
            user_email=ec_email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=500, detail=f"Failed to upload key: {str(e)}")

@router.post("/retrieve-signature-key")
def retrieve_signature_key(
    request: Request,
    db: Session = Depends(get_db),
    ec_creds: tuple = Depends(get_ec_credentials)
):
    """Retrieve and decrypt signature key (for admin use)"""
    ec_email, ec_password = ec_creds
    
    # Verify EC is authenticated
    ec = db.query(Admin).filter(
        Admin.email == ec_email,
        Admin.role == 'ec'
    ).first()
    
    if not ec or not verify_password(ec_password, ec.password_hash):
        raise HTTPException(status_code=401, detail="Invalid EC credentials")
    
    # Get key from admin record
    admin = db.query(Admin).filter(Admin.role == 'admin').first()
    if not admin or not admin.encrypted_signature_key:
        raise HTTPException(status_code=404, detail="Signature key not uploaded yet")
    
    try:
        # Decrypt the key
        decrypted_key = decrypt_key_with_password(admin.encrypted_signature_key, ec_password)
        
        AuditService.log_event(
            db=db,
            action_type="ec_retrieve_signature_key",
            action_details="Signature key retrieved and decrypted for admin use",
            user_email=ec_email,
            status="success",
            request=request
        )
        
        return {
            "private_key": decrypted_key
        }
    except ValueError as e:
        AuditService.log_event(
            db=db,
            action_type="ec_retrieve_signature_key",
            action_details=f"Failed - {str(e)}",
            user_email=ec_email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        AuditService.log_event(
            db=db,
            action_type="ec_retrieve_signature_key",
            action_details=f"Failed - {str(e)}",
            user_email=ec_email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=500, detail="Failed to decrypt key")

@router.post("/retrieve-encryption-key")
def retrieve_encryption_key(
    request: Request,
    db: Session = Depends(get_db),
    ec_creds: tuple = Depends(get_ec_credentials)
):
    """Retrieve and decrypt encryption key (for admin use)"""
    ec_email, ec_password = ec_creds
    
    # Verify EC is authenticated
    ec = db.query(Admin).filter(
        Admin.email == ec_email,
        Admin.role == 'ec'
    ).first()
    
    if not ec or not verify_password(ec_password, ec.password_hash):
        raise HTTPException(status_code=401, detail="Invalid EC credentials")
    
    # Get key from admin record
    admin = db.query(Admin).filter(Admin.role == 'admin').first()
    if not admin or not admin.encrypted_encryption_key:
        raise HTTPException(status_code=404, detail="Encryption key not uploaded yet")
    
    try:
        # Decrypt the key
        decrypted_key = decrypt_key_with_password(admin.encrypted_encryption_key, ec_password)
        
        AuditService.log_event(
            db=db,
            action_type="ec_retrieve_encryption_key",
            action_details="Encryption key retrieved and decrypted for admin use",
            user_email=ec_email,
            status="success",
            request=request
        )
        
        return {
            "private_key": decrypted_key
        }
    except ValueError as e:
        AuditService.log_event(
            db=db,
            action_type="ec_retrieve_encryption_key",
            action_details=f"Failed - {str(e)}",
            user_email=ec_email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        AuditService.log_event(
            db=db,
            action_type="ec_retrieve_encryption_key",
            action_details=f"Failed - {str(e)}",
            user_email=ec_email,
            status="failure",
            request=request
        )
        raise HTTPException(status_code=500, detail="Failed to decrypt key")

@router.get("/check-keys-uploaded")
def check_keys_uploaded(db: Session = Depends(get_db)):
    """Public endpoint to check if EC has uploaded keys (for admin dashboard)"""
    admin = db.query(Admin).filter(Admin.role == 'admin').first()
    
    return {
        "signature_key_uploaded": bool(admin.encrypted_signature_key) if admin else False,
        "encryption_key_uploaded": bool(admin.encrypted_encryption_key) if admin else False
    }