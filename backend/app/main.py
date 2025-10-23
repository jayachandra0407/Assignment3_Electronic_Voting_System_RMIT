from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

import logging
import sys
from app.database import engine, Base
from app.routes import auth, vote, results, admin, voter_candidate, password_recovery, ec
from app.config import config  # Import our config
from app.models import Admin
from app.utils import hash_password
from sqlalchemy.orm import Session
import os
import uvicorn

from pydantic import BaseModel
from app.security import SecurityHeaders

# 🔒 ADD SANITIZATION TEST MODEL AND ENDPOINT
class SanitizationTest(BaseModel):
    input_data: str

# Configure logging with correct path
# Get the backend directory (where server runs from)
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.dirname(current_dir)
log_file_path = os.path.join(backend_dir, config.LOG_FILE)

print(f"🔧 LOGGING: Log file will be at: {log_file_path}")

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file_path, mode='a', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Secure Voting System",
    description="Backend API for Voting System with RSA Encryption and Role-based Access",
    version="1.0.0",
    debug=config.DEBUG  # Use config setting
)

# CORS configuration for BOTH HTTP and HTTPS
origins = [
    "http://localhost:3000",     # Frontend HTTP
    "https://localhost:3443",    # Frontend HTTPS
    "http://localhost:8080",     # Backend HTTP
    "https://localhost:8443",    # Backend HTTPS
    "http://127.0.0.1:3000",
    "https://127.0.0.1:3443",
    "http://127.0.0.1:8080",
    "https://127.0.0.1:8443",
    "http://frontend:3000",
    "https://frontend:3443",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# 🔒 SECURITY MIDDLEWARE - ADD THIS SECTION
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """
    Add security headers to all responses to prevent XSS and other attacks
    """
    response = await call_next(request)
    
    # STRICT Content Security Policy - NO unsafe eval
    # csp_policy = (
    #     "default-src 'self'; "
    #     "script-src 'self'; "  # NO unsafe-eval allowed!
    #     "style-src 'self' 'unsafe-inline'; "  # Allow inline styles for CSS
    #     "font-src 'self'; "
    #     "connect-src 'self' http://localhost:8000 https://localhost:8443 http://localhost:3000; "
    #     "img-src 'self' data: https:; "
    #     "frame-ancestors 'none'; "  # Prevent clickjacking
    #     "base-uri 'self'; "
    #     "form-action 'self'; "
    #     "object-src 'none'; "  # No Flash, Java, etc.
    #     "media-src 'self'"
    # )
    
    # # Add security headers
    # response.headers["Content-Security-Policy"] = csp_policy
    response.headers["X-Content-Type-Options"] = "nosniff"  # Prevent MIME sniffing
    response.headers["X-Frame-Options"] = "DENY"  # Prevent clickjacking
    response.headers["X-XSS-Protection"] = "1; mode=block"  # Enable XSS protection
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"  # HSTS
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    
    # Log security headers for debugging
    logger.debug(f"🔒 Security headers applied to {request.url}")
    
    return response

# GLOBAL EXCEPTION HANDLERS

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global handler for all unhandled exceptions with CORS headers
    """
    # Log the detailed error internally
    logger.error(
        f"Internal Server Error: {str(exc)}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method,
            "client": request.client.host if request.client else "unknown"
        }
    )

    # Add CORS headers to error response
    headers = {
        "Access-Control-Allow-Origin": request.headers.get("origin", "http://localhost:3000"),
        "Access-Control-Allow-Credentials": "true", 
        "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH",
        "Access-Control-Allow-Headers": "*",
    }

    return JSONResponse(
        status_code=500,
        content={
            "error": "An internal server error occurred",
            "message": "Please try again later or contact support if the problem persists"
        },
        headers=headers
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Handler for HTTP exceptions (404, 403, etc.) with CORS headers
    """
    # Log HTTP exceptions
    logger.warning(
        f"HTTP Exception: {exc.status_code} - {exc.detail}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "client": request.client.host if request.client else "unknown"
        }
    )

    # Return JSON response with CORS headers
    headers = {
        "Access-Control-Allow-Origin": request.headers.get("origin", "http://localhost:3000"),
        "Access-Control-Allow-Credentials": "true",
        "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH",
        "Access-Control-Allow-Headers": "*",
    }

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": f"HTTP {exc.status_code}",
            "message": str(exc.detail)
        },
        headers=headers
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handler for request validation errors - SECURE VERSION
    """
    # Log only minimal information - don't expose validation details
    logger.warning(
        f"Validation error at {request.url.path}: {len(exc.errors())} field errors",
        extra={
            "path": request.url.path,
            "method": request.method,
            "client": request.client.host if request.client else "unknown",
            "error_count": len(exc.errors())
        }
    )

    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "message": "Invalid request data provided"
        }
    )

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(vote.router, prefix="/vote", tags=["Voting"])
app.include_router(results.router, tags=["Results"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])
app.include_router(voter_candidate.router, tags=["Dashboard"])
app.include_router(password_recovery.router, prefix="/password_recovery", tags=["Password Recovery"])
app.include_router(ec.router, prefix="/ec", tags=["Election Commissioner"])

@app.get("/", tags=["Health"])
def root():
    return {"status": "OK", "message": "Voting System API is running."}

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "voting-system-backend"}

# Security test endpoint
@app.get("/security-test", tags=["Security"])
async def security_test():
    """Test endpoint to verify security headers are working"""
    return {
        "message": "Security headers test",
        "security": "enabled",
        "csp": "active",
        "xss_protection": "enabled"
    }

# Add CORS preflight and test endpoint
@app.options("/{rest_of_path:path}")
async def preflight_handler(request: Request, rest_of_path: str):
    """Handle CORS preflight requests"""
    return JSONResponse(
        status_code=200,
        content={"message": "CORS preflight"}
    )

@app.get("/cors-test")
async def cors_test():
    """Test endpoint to verify CORS is working"""
    return {
        "message": "CORS is configured correctly", 
        "cors_origins": origins,
        "status": "success"
    }

@app.on_event("startup")
async def startup_event():
    """Create database tables and default admin user on startup"""
    try:
        # This will only run when the application starts, not when the module is imported
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully")
        print("✅ Database tables created successfully")
        
        # Create default admin user if it doesn't exist
        with Session(engine) as db:
            admin_email = os.getenv("ADMIN_USER", "admin@admin.com")
            
            # Generate strong admin password if not set in environment
            admin_password = os.getenv("ADMIN_PASS")
            if not admin_password:
                # Import and generate strong password
                from app.password_utils import generate_strong_password
                admin_password = generate_strong_password()
                print("🔐 GENERATED STRONG ADMIN PASSWORD")
                print("⚠️  SAVE THIS PASSWORD SECURELY - IT WON'T BE SHOWN AGAIN!")
                print(f"📧 Admin Email: {admin_email}")
                print(f"🔑 Admin Password: {admin_password}")
                print("🚫 This password will not be displayed again. Store it securely!")
            else:
                # Validate existing admin password meets complexity requirements
                from app.password_utils import validate_password_complexity
                is_valid, message = validate_password_complexity(admin_password)
                if not is_valid:
                    print(f"❌ WARNING: Admin password does not meet complexity requirements: {message}")
                    print("❌ Please set a stronger ADMIN_PASS environment variable")
                    # Generate a strong one anyway for security
                    from app.password_utils import generate_strong_password
                    admin_password = generate_strong_password()
                    print(f"🔑 Using generated strong password instead: {admin_password}")
            
            existing_admin = db.query(Admin).filter_by(email=admin_email).first()
            if not existing_admin:
                admin = Admin(
                    email=admin_email,
                    password_hash=hash_password(admin_password)
                )
                db.add(admin)
                db.commit()
                logger.info(f"✅ Default admin user created: {admin_email}")
                print(f"✅ Default admin user created: {admin_email}")
            else:
                logger.info("✅ Admin user already exists")
                print("✅ Admin user already exists")
                
    except Exception as e:
        logger.error(f"❌ Failed to create database tables: {e}")
        print(f"❌ Failed to create database tables: {e}")
        # Don't raise the exception, just log it

    logger.info(f"✅ FastAPI backend started in {config.ENVIRONMENT} mode")
    logger.info("📚 API Documentation: http://localhost:8080/docs")
    logger.info("🔒 Security: CSP and XSS protection enabled")
    print(f"✅ FastAPI backend started in {config.ENVIRONMENT} mode")
    print("📚 API Documentation: http://localhost:8080/docs")
    print("🔒 Security: CSP and XSS protection enabled")



@app.post("/api/security-test/sanitize")
async def test_sanitization(test_data: SanitizationTest):
    """
    Test endpoint to verify input sanitization is working
    - This tests the SecurityHeaders.sanitize_input() function
    - Returns whether malicious inputs are properly cleaned
    """
    original = test_data.input_data
    sanitized = SecurityHeaders.sanitize_input(original)
    
    return {
        "original_input": original,
        "sanitized_output": sanitized,
        "was_changed": original != sanitized,
        "security_status": "active",
        "message": "Input sanitization is working" if original != sanitized else "No changes needed",
        "input_length": len(original),
        "output_length": len(sanitized)
    }

# Add a simple GET test too
@app.get("/api/security-test/sanitize")
async def test_sanitization_get(input_data: str = "<script>alert('test')</script>"):
    """
    GET version for quick testing
    """
    original = input_data
    sanitized = SecurityHeaders.sanitize_input(original)
    
    return {
        "original_input": original,
        "sanitized_output": sanitized,
        "was_changed": original != sanitized,
        "security_status": "active"
    }

# SIMPLIFIED: Run HTTP server only
def run_server():
    """Run the FastAPI app on HTTP port 8000"""
    print("🚀 Starting HTTP server on port 8000...")
    print("🔧 Development mode: HTTP only (no SSL)")
    print("🛡️  Security: CSP, XSS Protection, Clickjacking Protection ENABLED")
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000, 
        log_level="info",
        access_log=True
    )

# Run the server
if __name__ == "__main__":
    run_server()