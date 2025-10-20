# backend/app/create_tables.py
from database import engine, Base
from models import Admin, Voter, Candidate, Vote, DecryptedVote, Result, SystemSettings, AuditLog

def create_tables():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ All database tables created successfully!")
    print("   Including new security columns: failed_login_attempts, last_login_attempt, requires_password_change")

if __name__ == "__main__":
    create_tables()