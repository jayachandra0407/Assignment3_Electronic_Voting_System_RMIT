from fastapi import APIRouter, HTTPException, Depends, Request  # ADD Request import
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.models import Admin
from app import models  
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
from app.audit_service import AuditService  # ADD this import

router = APIRouter()

class DecryptRequest(BaseModel):
    private_key: str

class EndElectionRequest(BaseModel):
    signature_private_key: str

@router.get("/stats")
def admin_stats(request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """Get admin dashboard statistics"""
    try:
        stats = get_admin_stats(db)
        stats['results_announced'] = are_results_announced(db)
        stats['election_ended'] = is_election_ended(db)
        AuditService.log_admin_action(db, "system", "view_stats", "Viewed admin statistics", request)
        return stats
    except Exception as e:
        print(f"Error in /admin/stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")

@router.get("/get-signature")
def get_signature(request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """Get the stored election signature and hash"""
    try:
        admin = db.query(Admin).first()
        
        if not admin or not admin.election_hash or not admin.election_signature:
            raise HTTPException(status_code=404, detail="No signature found")

        AuditService.log_admin_action(db, "system", "get_signature", "Retrieved election signature", request)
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
def decrypt_endpoint(request_data: DecryptRequest, request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """Decrypt all votes using the provided ENCRYPTION private key."""

    # Check if election has ended
    if not is_election_ended(db):
        AuditService.log_admin_action(db, "system", "decrypt_votes", "Failed - Election not ended", request)
        raise HTTPException(
            status_code=403,
            detail="Cannot decrypt: Election must be ended first"
        )

    try:
        totals, decrypted_count = decrypt_votes(db, request_data.private_key)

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

        AuditService.log_admin_action(db, "system", "decrypt_votes", f"Decrypted {decrypted_count} votes", request)
        return {
            "status": "ok",
            "message": f"Successfully decrypted {decrypted_count} votes",
            "totals": results_with_names,
            "decrypted_count": decrypted_count
        }
    except ValueError as e:
        AuditService.log_admin_action(db, "system", "decrypt_votes", f"Failed - {str(e)}", request)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Error in /admin/decrypt: {str(e)}")
        AuditService.log_admin_action(db, "system", "decrypt_votes", f"Failed - {str(e)}", request)
        raise HTTPException(status_code=500, detail=f"Decryption failed: {str(e)}")

@router.post("/verify-integrity")
def verify_integrity_endpoint(request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """Verify decryption integrity - returns combined hash of all votes"""
    try:
        verification_result = verify_decryption_integrity(db)
        AuditService.log_admin_action(db, "system", "verify_integrity", "Verified decryption integrity", request)
        return verification_result
    except Exception as e:
        print(f"Error in /admin/verify-integrity: {str(e)}")
        AuditService.log_admin_action(db, "system", "verify_integrity", f"Failed - {str(e)}", request)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/verify-signature")
def verify_signature_endpoint(request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """
    Verify the digital signature of the election.
    Compares stored signature against newly calculated hash from decrypted votes.
    """
    try:
        result = verify_election_signature(db)
        AuditService.log_admin_action(db, "system", "verify_signature", "Verified election signature", request)
        return result
    except Exception as e:
        print(f"Error in /admin/verify-signature: {str(e)}")
        AuditService.log_admin_action(db, "system", "verify_signature", f"Failed - {str(e)}", request)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/announce")
def announce_endpoint(request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """Announce results publicly (enables results page for everyone)."""

    # Must have ended election first
    if not is_election_ended(db):
        AuditService.log_admin_action(db, "system", "announce_results", "Failed - Election not ended", request)
        raise HTTPException(
            status_code=403,
            detail="Cannot announce: Election must be ended first"
        )

    # Must have decrypted votes
    verification = verify_decryption_integrity(db)
    if not verification['verified']:
        AuditService.log_admin_action(db, "system", "announce_results", "Failed - Votes not decrypted", request)
        raise HTTPException(
            status_code=400,
            detail="Cannot announce: Not all votes are decrypted"
        )

    # Must have verified signature
    signature_check = verify_election_signature(db)
    if not signature_check['verified']:
        AuditService.log_admin_action(db, "system", "announce_results", "Failed - Signature verification failed", request)
        raise HTTPException(
            status_code=400,
            detail="Cannot announce: Digital signature verification failed"
        )

    try:
        announce_results(db)
        AuditService.log_admin_action(db, "system", "announce_results", "Announced election results", request)
        
        return {
            "message": "Results announced successfully!",
            "announced": True,
            "verification_hash": verification['hash']
        }
    except Exception as e:
        print(f"Error in /admin/announce: {str(e)}")
        AuditService.log_admin_action(db, "system", "announce_results", f"Failed - {str(e)}", request)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/end-election")
def end_election_endpoint(request_data: EndElectionRequest, request: Request, db: Session = Depends(get_db)):  # ADD request parameter
    """
    PERMANENTLY END THE ELECTION (FIRST STEP):
    - Close all registration and voting
    - Generate final hash of all votes (before decryption)
    - Create digital signature using SIGNATURE private key
    - Store both in admin table
    """

    # Check if already ended
    if is_election_ended(db):
        AuditService.log_admin_action(db, "system", "end_election", "Failed - Already ended", request)
        raise HTTPException(
            status_code=400,
            detail="Election has already been ended"
        )

    try:
        result = end_election(db, request_data.signature_private_key)
        AuditService.log_admin_action(db, "system", "end_election", "Ended election", request)
        return result
    except ValueError as e:
        AuditService.log_admin_action(db, "system", "end_election", f"Failed - {str(e)}", request)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Error in /admin/end-election: {str(e)}")
        AuditService.log_admin_action(db, "system", "end_election", f"Failed - {str(e)}", request)
        raise HTTPException(status_code=500, detail=f"Failed to end election: {str(e)}")

# ADD these new endpoints for audit log viewing
@router.get("/audit-logs")
def get_audit_logs(
    skip: int = 0,
    limit: int = 100,
    action_type: str = None,
    user_email: str = None,
    db: Session = Depends(get_db)
):
    """Get audit logs (admin only)"""
    query = db.query(models.AuditLog)
    
    if action_type:
        query = query.filter(models.AuditLog.action_type == action_type)
    if user_email:
        query = query.filter(models.AuditLog.user_email == user_email)
    
    logs = query.order_by(models.AuditLog.timestamp.desc()).offset(skip).limit(limit).all()
    
    return {
        "logs": [
            {
                "id": log.id,
                "timestamp": log.timestamp.isoformat(),
                "user_email": log.user_email,
                "action_type": log.action_type,
                "action_details": log.action_details,
                "ip_address": log.ip_address,
                "status": log.status,
                "resource_id": log.resource_id
            }
            for log in logs
        ],
        "total": query.count()
    }

@router.get("/audit-logs/stats")
def get_audit_stats(db: Session = Depends(get_db)):
    """Get audit log statistics"""
    from sqlalchemy import func
    
    stats = db.query(
        models.AuditLog.action_type,
        models.AuditLog.status,
        func.count(models.AuditLog.id).label('count')
    ).group_by(models.AuditLog.action_type, models.AuditLog.status).all()
    
    return {
        "statistics": [
            {
                "action_type": stat.action_type,
                "status": stat.status,
                "count": stat.count
            }
            for stat in stats
        ]
    }