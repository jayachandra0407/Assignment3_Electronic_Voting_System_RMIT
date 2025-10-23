from fastapi import APIRouter, HTTPException, Depends, Request  # ADD Request import
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.crypto import load_public_key_from_file, encrypt_with_public_key
from app.admin import is_election_ended
from app.audit_service import AuditService  # ADD this import
import os

router = APIRouter()

class CastPayload(BaseModel):
    voter_email: str
    candidate_id: int

@router.post("/cast")
def cast_vote(payload: CastPayload, request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """Cast a vote (works for both voters and candidates)"""

    # Check if election has ended
    if is_election_ended(db):
        AuditService.log_vote_cast(db, payload.voter_email, "failure", request)
        raise HTTPException(
            status_code=403,
            detail="Election has ended. Voting is permanently closed."
        )

    # Check if it's a voter
    user = db.query(models.Voter).filter(models.Voter.email == payload.voter_email).first()
    is_candidate = False

    # If not found in voters, check candidates
    if not user:
        user = db.query(models.Candidate).filter(models.Candidate.email == payload.voter_email).first()     
        is_candidate = True
    
    if not user:
        AuditService.log_vote_cast(db, payload.voter_email, "failure", request)
        raise HTTPException(status_code=404, detail="User not found")

    if user.has_voted:
        AuditService.log_vote_cast(db, payload.voter_email, "failure", request)
        raise HTTPException(status_code=400, detail="You have already voted")

    # Verify candidate exists
    candidate = db.query(models.Candidate).filter_by(id=payload.candidate_id).first()
    if not candidate:
        AuditService.log_vote_cast(db, payload.voter_email, "failure", request)
        raise HTTPException(status_code=404, detail="Candidate not found")

    # Prepare vote plaintext
    plaintext = str(payload.candidate_id)

    # Load VOTE ENCRYPTION public key
    public_key_path = os.getenv("PUBLIC_KEY_PATH", "/app/app/keys/vote_encryption_pub.key")
    try:
        pub = load_public_key_from_file(public_key_path)
    except Exception as e:
        AuditService.log_vote_cast(db, payload.voter_email, "failure", request)
        raise HTTPException(status_code=500, detail=f"Public key error: {str(e)}")

    # Encrypt the vote
    try:
        encrypted = encrypt_with_public_key(pub, plaintext)
    except Exception as e:
        AuditService.log_vote_cast(db, payload.voter_email, "failure", request)
        raise HTTPException(status_code=500, detail=f"Encryption error: {str(e)}")

    # Save vote (NO vote_hash!)
    new_vote = models.Vote(
        encrypted_vote=encrypted,
        decrypted=False
    )
    db.add(new_vote)

    # Mark user as voted
    user.has_voted = True

    db.commit()
    db.refresh(new_vote)

    # Log successful vote cast
    AuditService.log_vote_cast(db, payload.voter_email, "success", request)

    return {
        "message": "Vote successfully cast! Thank you for participating.",
        "vote_id": new_vote.id
    }