from passlib.context import CryptContext

# Use bcrypt directly without SHA256 pre-hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    # Truncate password to 72 bytes if needed (bcrypt limitation)
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        password = password_bytes.decode('utf-8', errors='ignore')
    
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its bcrypt hash"""
    # Truncate password to 72 bytes if needed
    password_bytes = plain_password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        plain_password = password_bytes.decode('utf-8', errors='ignore')
    
    return pwd_context.verify(plain_password, hashed_password)

answer_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_answer(answer: str) -> str:
    """Hash a recovey question answer using bcypt"""
     # Truncate password to 72 bytes if needed (bcrypt limitation)
    answer_bytes = answer.encode('utf-8')
    if len(answer_bytes) > 72:
        answer_bytes = answer_bytes[:72]
        answer = answer_bytes.decode('utf-8', errors='ignore')
    
    return pwd_context.hash(answer)

def verify_answer(plain_answer: str, hashed_answer: str) -> bool:
    """Verify a recovery question answer against its bcrypt hash"""
    # Truncate password to 72 bytes if needed
    answer_bytes = plain_answer.encode('utf-8')
    if len(answer_bytes) > 72:
        answer_bytes = answer_bytes[:72]
        plain_answer = answer_bytes.decode('utf-8', errors='ignore')
    
    return pwd_context.verify(plain_answer, hashed_answer)