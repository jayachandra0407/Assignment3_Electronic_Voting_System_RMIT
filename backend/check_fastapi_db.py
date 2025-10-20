# check_fastapi_db.py
import sys
import os

# Add the current directory to Python path so it can find your modules
sys.path.append(os.path.dirname(__file__))

from app.database import SessionLocal, engine
from app.models import Vote, Voter, Candidate

def check_fastapi_database():
    try:
        db = SessionLocal()
        
        print("=" * 60)
        print("FASTAPI DATABASE CONNECTION CHECK")
        print("=" * 60)
        
        print(f"Database URL: {engine.url}")
        print(f"Database file: {str(engine.url).replace('sqlite:///', '')}")
        
        # Check all tables
        print("\n1. TABLE COUNTS:")
        print("-" * 40)
        vote_count = db.query(Vote).count()
        voter_count = db.query(Voter).count()
        candidate_count = db.query(Candidate).count()
        
        print(f"   Votes: {vote_count}")
        print(f"   Voters: {voter_count}") 
        print(f"   Candidates: {candidate_count}")
        
        # Check votes in detail
        print("\n2. VOTES DETAIL:")
        print("-" * 40)
        votes = db.query(Vote).all()
        if votes:
            for vote in votes:
                print(f"   🗳️  Vote ID: {vote.id}")
                print(f"      Encrypted length: {len(vote.encrypted_vote) if vote.encrypted_vote else 0}")
                print(f"      Encrypted preview: {vote.encrypted_vote[:50] if vote.encrypted_vote else 'EMPTY'}")
                print(f"      Decrypted: {vote.decrypted}")
                print(f"      Timestamp: {vote.timestamp}")
                print("   " + "-" * 30)
        else:
            print("   ❌ No votes found via SQLAlchemy!")
            
        # Check voters who have voted
        print("\n3. VOTERS WHO HAVE VOTED:")
        print("-" * 40)
        voters_voted = db.query(Voter).filter(Voter.has_voted == True).all()
        print(f"   Voters marked as voted: {len(voters_voted)}")
        for voter in voters_voted:
            print(f"      {voter.name} ({voter.email})")
        
        db.close()
        
        print("\n" + "=" * 60)
        print("ANALYSIS:")
        if vote_count == 0 and len(voters_voted) > 0:
            print("❌ ISSUE: Voters are marked as 'has_voted=True' but no votes in database!")
            print("   This suggests votes were not properly saved to the database.")
        elif vote_count == 0:
            print("✅ No votes in database - this matches the empty votes table.")
        else:
            print("✅ Votes found in database.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_fastapi_database()