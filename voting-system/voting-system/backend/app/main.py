from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import engine, Base
from app.routes import voter, candidate, vote, admin, results
import os

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize app
app = FastAPI(title="Voting System")

# Include routers
app.include_router(voter.router, prefix="/voter", tags=["voter"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
app.include_router(results.router)
app.include_router(candidate.router, prefix="/candidate", tags=["candidate"])
app.include_router(vote.router, prefix="/vote", tags=["vote"])

# Serve static files (frontend)
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend")

@app.get("/")
def read_root():
    index_path = os.path.join(frontend_dir, "index.html")
    return FileResponse(index_path)
