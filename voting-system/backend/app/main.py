from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
import sys
from app.database import engine, Base
from app.routes import auth, vote, results, admin, voter_candidate
from app.config import config  # Import our config

# Create all tables
Base.metadata.create_all(bind=engine)

# Configure logging based on environment
# import os
# log_file_path = os.path.join(os.path.dirname(__file__), config.LOG_FILE)
# logging.basicConfig(
#     level=getattr(logging, config.LOG_LEVEL),
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     handlers=[
#         logging.FileHandler(log_file_path),  # Log to file with full path
#         logging.StreamHandler(sys.stdout)    # Also print to console
#     ]
# )

# Configure logging with correct path
import os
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

# Test that file logging works
# logger.error("🔒 SECURITY: Error logging system INITIALIZED successfully")

app = FastAPI(
    title="Secure Voting System",
    description="Backend API for Voting System with RSA Encryption and Role-based Access",
    version="1.0.0",
    debug=config.DEBUG  # Use config setting
)

# CORS configuration
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://frontend:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GLOBAL EXCEPTION HANDLERS

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global handler for all unhandled exceptions
    Prevents stack traces from being exposed to users
    """
    # Log the detailed error internally
    logger.error(
        f"Internal Server Error: {str(exc)}",
        exc_info=True,  # This includes the full stack trace in logs
        extra={
            "path": request.url.path,
            "method": request.method,
            "client": request.client.host if request.client else "unknown"
        }
    )
    
    # Return generic error message to user
    return JSONResponse(
        status_code=500,
        content={
            "error": "An internal server error occurred",
            "message": "Please try again later or contact support if the problem persists"
        }
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Handler for HTTP exceptions (404, 403, etc.)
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
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": f"HTTP {exc.status_code}",
            "message": str(exc.detail)
        }
    )

# @app.exception_handler(Exception)
# async def global_exception_handler(request: Request, exc: Exception):
#     """
#     Global handler for all unhandled exceptions
#     Prevents stack traces from being exposed to users
#     """
#     # FORCE LOGGING - Write directly to file
#     # import traceback
#     # with open("app/app_errors.log", "a") as f:
#     #     f.write(f"ERROR: {str(exc)}\n")
#     #     f.write(f"TRACEBACK: {traceback.format_exc()}\n")
#     #     f.write("---\n")
    
#     # Also use the regular logger
#     logger.error(
#         f"Internal Server Error: {str(exc)}",
#         exc_info=True,
#         extra={
#             "path": request.url.path,
#             "method": request.method,
#             "client": request.client.host if request.client else "unknown"
#         }
#     )
    
#     # Return generic error message to user
#     return JSONResponse(
#         status_code=500,
#         content={
#             "error": "An internal server error occurred",
#             "message": "Please try again later or contact support if the problem persists"
#         }
#     )

# @app.exception_handler(RequestValidationError)
# async def validation_exception_handler(request: Request, exc: RequestValidationError):
#     """
#     Handler for request validation errors
#     """
#     # Log validation errors
#     logger.warning(
#         f"Validation error: {exc.errors()}",
#         extra={
#             "path": request.url.path,
#             "method": request.method,
#             "client": request.client.host if request.client else "unknown"
#         }
#     )
    
#     return JSONResponse(
#         status_code=422,
#         content={
#             "error": "Validation Error",
#             "message": "Invalid request data provided"
#         }
#     )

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

@app.get("/", tags=["Health"])
def root():
    return {"status": "OK", "message": "Voting System API is running."}

# @app.get("/test-500-error")
# def test_500_error():
# """This will definitely trigger a 500 error and be logged to file"""
# # This will raise an unhandled exception
# result = 1 / 0  # Division by zero - guaranteed 500 error
# return {"message": "This should never be reached"}

# @app.get("/test-500")
# def test_500():
#     """Force a 500 error for testing"""
#     # This will definitely cause a 500 error
#     raise Exception("This is a test 500 error for security verification")

@app.on_event("startup")
async def startup_event():
    logger.info(f"✅ FastAPI backend started in {config.ENVIRONMENT} mode")
    logger.info("📚 API Documentation: http://localhost:8080/docs")
    logger.info("🔒 Security: Debug mode disabled, error handling enabled")
    print(f"✅ FastAPI backend started in {config.ENVIRONMENT} mode")
    print("📚 API Documentation: http://localhost:8080/docs")
    print("🔒 Security: Error handling protection enabled")