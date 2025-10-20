from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime, timedelta
import jwt
from .keys.jwt_key_manager import get_jwt_signing_key, get_jwt_verification_key

# Security scheme for Bearer token
security = HTTPBearer()

def create_jwt_token(user_id: str, role: str = "voter"):
    """
    Create a JWT token for authenticated users
    """
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(hours=24),
        'iat': datetime.utcnow()
    }
    
    private_key = get_jwt_signing_key()
    token = jwt.encode(payload, private_key, algorithm='RS256')
    return token

def verify_jwt_token(token: str):
    """
    Verify and decode a JWT token
    """
    try:
        public_key = get_jwt_verification_key()
        payload = jwt.decode(token, public_key, algorithms=['RS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    FastAPI dependency to get current user from JWT token
    """
    token = credentials.credentials
    payload = verify_jwt_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    
    return {
        'user_id': payload.get('user_id'),
        'role': payload.get('role')
    }

# Dependency for admin-only routes
async def get_current_admin(user: dict = Depends(get_current_user)):
    """
    FastAPI dependency to verify admin role
    """
    if user.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return user

# Simple user authentication (replace with your actual user validation)
def authenticate_user(user_id: str, password: str):
    """
    PLACEHOLDER: Replace with your actual user authentication
    For now, accepts any user_id/password for testing
    """
    # TODO: Integrate with your user database
    return bool(user_id and password)