from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.models import Admin
from app.database import get_db
from app.admin import (
    decrypt_votes, 
    verify_decryption_integrity,
    get_admin_stats,
    announce_results,
    are_results_announced,
    end_election,
    is_election_ended,
    verify_election_signature
)

router = APIRouter()

class DecryptRequest(BaseModel):
    private_key: str

class EndElectionRequest(BaseModel):
    signature_private_key: str

@router.get("/stats")
def admin_stats(db: Session = Depends(get_db)):
    """Get admin dashboard statistics"""
    try:
        stats = get_admin_stats(db)
        stats['results_announced'] = are_results_announced(db)
        stats['election_ended'] = is_election_ended(db)
        return stats
    except Exception as e:
        print(f"Error in /admin/stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")

@router.get("/get-signature")
def get_signature(db: Session = Depends(get_db)):
    """Get the stored election signature and hash"""
    try:
        admin = db.query(Admin).first()
        
        if not admin or not admin.election_hash or not admin.election_signature:
            raise HTTPException(status_code=404, detail="No signature found")
        
        return {
            "hash": admin.election_hash,
            "signature": admin.election_signature
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in /admin/get-signature: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/decrypt")
def decrypt_endpoint(request: DecryptRequest, db: Session = Depends(get_db)):
    """Decrypt all votes using the provided ENCRYPTION private key."""
    
    # Check if election has ended
    if not is_election_ended(db):
        raise HTTPException(
            status_code=403, 
            detail="Cannot decrypt: Election must be ended first"
        )
    
    try:
        totals, decrypted_count = decrypt_votes(db, request.private_key)
        
        from app.models import Candidate
        results_with_names = []
        for candidate_id, count in totals.items():
            candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
            if candidate:
                results_with_names.append({
                    "candidate_id": candidate_id,
                    "name": candidate.name,
                    "votes": count
                })
        
        return {
            "status": "ok",
            "message": f"Successfully decrypted {decrypted_count} votes",
            "totals": results_with_names,
            "decrypted_count": decrypted_count
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Error in /admin/decrypt: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Decryption failed: {str(e)}")

@router.post("/verify-integrity")
def verify_integrity_endpoint(db: Session = Depends(get_db)):
    """Verify decryption integrity - returns combined hash of all votes"""
    try:
        verification_result = verify_decryption_integrity(db)
        return verification_result
    except Exception as e:
        print(f"Error in /admin/verify-integrity: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/verify-signature")
def verify_signature_endpoint(db: Session = Depends(get_db)):
    """
    Verify the digital signature of the election.
    Compares stored signature against newly calculated hash from decrypted votes.
    """
    try:
        result = verify_election_signature(db)
        return result
    except Exception as e:
        print(f"Error in /admin/verify-signature: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/announce")
def announce_endpoint(db: Session = Depends(get_db)):
    """Announce results publicly (enables results page for everyone)."""
    
    # Must have ended election first
    if not is_election_ended(db):
        raise HTTPException(
            status_code=403, 
            detail="Cannot announce: Election must be ended first"
        )
    
    # Must have decrypted votes
    verification = verify_decryption_integrity(db)
    if not verification['verified']:
        raise HTTPException(
            status_code=400, 
            detail="Cannot announce: Not all votes are decrypted"
        )
    
    # Must have verified signature
    signature_check = verify_election_signature(db)
    if not signature_check['verified']:
        raise HTTPException(
            status_code=400, 
            detail="Cannot announce: Digital signature verification failed"
        )
    
    try:
        announce_results(db)
        
        return {
            "message": "Results announced successfully!", 
            "announced": True,
            "verification_hash": verification['hash']
        }
    except Exception as e:
        print(f"Error in /admin/announce: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/end-election")
def end_election_endpoint(request: EndElectionRequest, db: Session = Depends(get_db)):
    """
    PERMANENTLY END THE ELECTION (FIRST STEP):
    - Close all registration and voting
    - Generate final hash of all votes (before decryption)
    - Create digital signature using SIGNATURE private key
    - Store both in admin table
    """
    
    # Check if already ended
    if is_election_ended(db):
        raise HTTPException(
            status_code=400, 
            detail="Election has already been ended"
        )
    
    try:
        result = end_election(db, request.signature_private_key)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Error in /admin/end-election: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to end election: {str(e)}")