from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import auth, vote, results, admin, voter_candidate, password_recovery

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Secure Voting System",
    description="Backend API for Voting System with RSA Encryption and Role-based Access",
    version="1.0.0",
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

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(vote.router, prefix="/vote", tags=["Voting"])
app.include_router(results.router, tags=["Results"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])
app.include_router(voter_candidate.router, tags=["Dashboard"])
app.include_router(password_recovery.router, prefix="/password_recovery", tags=["Password Recovery"])


@app.get("/", tags=["Health"])
def root():
    return {"status": "OK", "message": "Voting System API is running."}

@app.on_event("startup")
async def startup_event():
    print("✅ FastAPI backend started on port 8080")
    print("📚 API Documentation: http://localhost:8080/docs")