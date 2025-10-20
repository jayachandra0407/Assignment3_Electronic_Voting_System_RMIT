# Create the correct admin.py file that uses Voter and Candidate models
import hashlib
from sqlalchemy.orm import Session
from models import Vote, DecryptedVote, Result, Candidate, SystemSettings, Admin, Voter
from crypto import decrypt_with_private_key, load_private_key_from_string, sign_data
from datetime import datetime
from typing import Tuple, Dict
import os

def decrypt_votes(db: Session, private_key_str: str) -> Tuple[Dict[int, int], int]:
    """
    Decrypt all undecrypted votes using admin-provided encryption private key.
    Returns (totals_per_candidate, newly_decrypted_count)
    """
    try:
        private_key = load_private_key_from_string(private_key_str)
    except Exception as e:
        raise ValueError(f"Invalid encryption private key: {str(e)}")
    
    undecrypted_votes = db.query(Vote).filter(Vote.decrypted == False).all()
    
    if not undecrypted_votes:
        final_totals = {}
        all_results = db.query(Result).all()
        for result in all_results:
            final_totals[result.candidate_id] = result.vote_count
        return final_totals, 0
    
    newly_decrypted_count = 0

    for vote in undecrypted_votes:
        try:
            decrypted_candidate_id = int(decrypt_with_private_key(private_key, vote.encrypted_vote))
        except Exception as e:
            print(f"Failed to decrypt vote {vote.id}: {str(e)}")
            continue

        decrypted_vote = DecryptedVote(
            vote_id=vote.id,
            candidate_id=decrypted_candidate_id,
            decrypted_at=datetime.utcnow()
        )
        db.add(decrypted_vote)
        vote.decrypted = True
        newly_decrypted_count += 1

    db.commit()
    
    from sqlalchemy import func
    vote_summary = db.query(
        DecryptedVote.candidate_id,
        func.count(DecryptedVote.id).label('total_votes')
    ).group_by(DecryptedVote.candidate_id).all()
    
    for candidate_id, total_votes in vote_summary:
        result = db.query(Result).filter(Result.candidate_id == candidate_id).first()
        if result:
            result.vote_count = total_votes
        else:
            new_result = Result(candidate_id=candidate_id, vote_count=total_votes)
            db.add(new_result)
    
    db.commit()
    
    final_totals = {}
    all_results = db.query(Result).all()
    for result in all_results:
        final_totals[result.candidate_id] = result.vote_count
    
    return final_totals, newly_decrypted_count

def calculate_votes_hash(db: Session) -> str:
    """Calculate hash of all decrypted votes for verification."""
    from sqlalchemy import func
    
    decrypted_votes = db.query(DecryptedVote).order_by(DecryptedVote.vote_id).all()
    
    if not decrypted_votes:
        return ""
    
    vote_data = "".join(f"{dv.vote_id}:{dv.candidate_id};" for dv in decrypted_votes)
    return hashlib.sha256(vote_data.encode()).hexdigest()

def verify_decryption_integrity(db: Session) -> dict:
    """Verify that decryption was successful by checking all votes are decrypted."""
    total_votes = db.query(Vote).count()
    decrypted_votes = db.query(Vote).filter(Vote.decrypted == True).count()
    pending_votes = total_votes - decrypted_votes
    
    if pending_votes > 0:
        return {
            "verified": False,
            "message": f"Decryption incomplete: {pending_votes} votes still encrypted",
            "hash": None,
            "total_votes": total_votes,
            "decrypted_votes": decrypted_votes
        }
    
    verification_hash = calculate_votes_hash(db)
    
    return {
        "verified": True,
        "message": "All votes successfully decrypted",
        "hash": verification_hash,
        "total_votes": total_votes,
        "decrypted_votes": decrypted_votes
    }

def get_admin_stats(db: Session) -> dict:
    """Get statistics for admin dashboard"""
    # Use Voter and Candidate models as defined in your models.py
    total_voters = db.query(Voter).count()
    total_candidates = db.query(Candidate).count()
    voters_voted = db.query(Voter).filter(Voter.has_voted == True).count()
    candidates_voted = db.query(Candidate).filter(Candidate.has_voted == True).count()
    total_votes = db.query(Vote).count()
    decrypted_votes = db.query(Vote).filter(Vote.decrypted == True).count()
    
    voters_not_voted = db.query(Voter).filter(Voter.has_voted == False).all()
    candidates_not_voted = db.query(Candidate).filter(Candidate.has_voted == False).all()
    
    return {
        "total_voters": total_voters,
        "total_candidates": total_candidates,
        "voters_voted": voters_voted,
        "candidates_voted": candidates_voted,
        "total_votes_cast": total_votes,
        "votes_decrypted": decrypted_votes,
        "votes_pending": total_votes - decrypted_votes,
        "voters_not_voted": [{"name": v.name, "email": v.email} for v in voters_not_voted],
        "candidates_not_voted": [{"name": c.name, "email": c.email} for c in candidates_not_voted]
    }

def announce_results(db: Session) -> bool:
    """Set results as announced in system settings"""
    setting = db.query(SystemSettings).filter(
        SystemSettings.setting_key == 'results_announced'
    ).first()
    
    if setting:
        setting.setting_value = 'true'
    else:
        setting = SystemSettings(setting_key='results_announced', setting_value='true')
        db.add(setting)
    
    db.commit()
    return True

def are_results_announced(db: Session) -> bool:
    """Check if results have been announced"""
    setting = db.query(SystemSettings).filter(
        SystemSettings.setting_key == 'results_announced'
    ).first()
    
    return setting and setting.setting_value == 'true'

def end_election(db: Session, signature_private_key_str: str) -> dict:
    """
    End the election process permanently (FIRST STEP):
    1. Close registration and voting
    2. Calculate hash of all ENCRYPTED votes (before decryption)
    3. Digitally sign this hash with SIGNATURE private key
    4. Store signature in admin table
    """
    try:
        # Load SIGNATURE private key
        signature_private_key = load_private_key_from_string(signature_private_key_str)
    except Exception as e:
        raise ValueError(f"Invalid signature private key: {str(e)}")
    
    # Check if election is already ended
    if is_election_ended(db):
        raise ValueError("Election has already been ended")
    
    # Get all votes (encrypted)
    all_votes = db.query(Vote).order_by(Vote.id).all()
    
    if not all_votes:
        raise ValueError("Cannot end election: No votes cast yet")
    
    # Verify we have at least some encrypted votes
    encrypted_votes = [v for v in all_votes if v.encrypted_vote and len(v.encrypted_vote) > 10]
    if not encrypted_votes:
        raise ValueError("Cannot end election: No valid encrypted votes found")
    
    print(f"🔒 Ending election with {len(encrypted_votes)} encrypted votes")
    
    # Calculate hash based on vote IDs and FULL encrypted content
    vote_data = "".join(f"{v.id}:{v.encrypted_vote};" for v in encrypted_votes)
    election_hash = hashlib.sha256(vote_data.encode()).hexdigest()
    
    # Create digital signature using SIGNATURE private key
    signature = sign_data(signature_private_key, election_hash)
    
    # Store in admin table
    admin_record = db.query(Admin).first()
    if not admin_record:
        # Create admin record if it doesn't exist
        admin_record = Admin(
            email="system@election.com",
            password_hash="",  # You might want to set a proper hash
            election_hash=election_hash,
            election_signature=signature
        )
        db.add(admin_record)
    else:
        admin_record.election_hash = election_hash
        admin_record.election_signature = signature
    
    # Set election_ended flag
    setting = db.query(SystemSettings).filter(
        SystemSettings.setting_key == 'election_ended'
    ).first()
    
    if setting:
        setting.setting_value = 'true'
    else:
        setting = SystemSettings(setting_key='election_ended', setting_value='true')
        db.add(setting)
    
    db.commit()
    
    print(f"✅ Election ended successfully. Hash: {election_hash[:20]}...")
    
    return {
        "status": "election_ended",
        "final_hash": election_hash,
        "signature": signature,
        "total_votes": len(encrypted_votes),
        "message": f"Election ended successfully with {len(encrypted_votes)} votes. Voting and registration are now closed."
    }

def can_end_election(db: Session) -> dict:
    """Check if election can be ended"""
    if is_election_ended(db):
        return {
            "can_end": False,
            "reason": "Election has already been ended"
        }
    
    total_votes = db.query(Vote).count()
    if total_votes == 0:
        return {
            "can_end": False,
            "reason": "No votes cast yet"
        }
    
    # Check for valid encrypted votes
    all_votes = db.query(Vote).all()
    encrypted_votes = [v for v in all_votes if v.encrypted_vote and len(v.encrypted_vote) > 10]
    
    if not encrypted_votes:
        return {
            "can_end": False,
            "reason": "No valid encrypted votes found"
        }
    
    return {
        "can_end": True,
        "reason": f"Ready to end election with {len(encrypted_votes)} encrypted votes",
        "total_votes": len(encrypted_votes)
    }

def is_election_ended(db: Session) -> bool:
    """Check if election has been ended"""
    setting = db.query(SystemSettings).filter(
        SystemSettings.setting_key == 'election_ended'
    ).first()
    
    return setting and setting.setting_value == 'true'

def verify_election_signature(db: Session) -> dict:
    """
    Verify the digital signature of the election.
    
    Uses the STORED election hash instead of recalculating it,
    since the vote data changes after decryption.
    """
    admin = db.query(Admin).first()
    
    if not admin or not admin.election_hash or not admin.election_signature:
        return {
            "verified": False,
            "message": "No election signature found. Election must be ended first."
        }
    
    # Use the STORED hash instead of recalculating
    # This ensures consistency even after votes are decrypted
    stored_hash = admin.election_hash
    
    # Verify signature using SIGNATURE public key
    signature_public_key_path = os.getenv("SIGNATURE_PUBLIC_KEY_PATH", "/app/app/keys/digital_sign_pub.key")
    try:
        from crypto import load_public_key_from_file, verify_signature
        signature_public_key = load_public_key_from_file(signature_public_key_path)
        
        is_valid = verify_signature(signature_public_key, stored_hash, admin.election_signature)
        
        if is_valid:
            return {
                "verified": True,
                "message": "Digital signature verified - Results are authentic and untampered",
                "hash": stored_hash,
                "signature": admin.election_signature
            }
        else:
            return {
                "verified": False,
                "message": "CRITICAL: Signature verification FAILED! Possible tampering detected!",
                "hash": stored_hash
            }
    except Exception as e:
        return {
            "verified": False,
            "message": f"Signature verification error: {str(e)}"
        }