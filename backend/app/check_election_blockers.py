import sys
import os
sys.path.append(os.path.dirname(__file__))

from database import get_db
from models import Vote, Voter, Candidate

def check_election_readiness():
    """Check what's preventing election from being ended"""
    print("🔍 Checking Election Readiness\n")
    
    db = next(get_db())
    
    # Check total votes
    total_votes = db.query(Vote).count()
    print(f"Total votes cast: {total_votes}")
    
    # Check voters who haven't voted
    voters_not_voted = db.query(Voter).filter(Voter.has_voted == False).count()
    print(f"Voters who haven't voted: {voters_not_voted}")
    
    # Check if election already ended
    from admin import is_election_ended
    election_ended = is_election_ended(db)
    print(f"Election already ended: {election_ended}")
    
    # Check can_end_election function
    from admin import can_end_election
    can_end_info = can_end_election(db)
    print(f"Can end election: {can_end_info}")
    
    print("\n📋 Recommendations:")
    if election_ended:
        print("✅ Election is already ended!")
    elif voters_not_voted > 0:
        print(f"⚠️  {voters_not_voted} voters haven't voted yet")
    elif total_votes == 0:
        print("⚠️  No votes cast yet - need at least some votes")
    else:
        print("✅ Ready to end election!")

if __name__ == "__main__":
    check_election_readiness()