import logging
from sqlalchemy.orm import Session
from models import AuditLog  # Use absolute import
from fastapi import Request
import json

class AuditService:
    @staticmethod
    def log_event(
        db: Session,
        action_type: str,
        action_details: str,
        user_email: str = None,
        status: str = "success",
        resource_id: str = None,
        additional_data: dict = None,
        request: Request = None
    ):
        try:
            ip_address = None
            user_agent = None
            
            if request:
                # Get client IP address
                if request.client:
                    ip_address = request.client.host
                # Get user agent
                user_agent = request.headers.get("user-agent")
            
            # Convert additional_data dict to JSON string for storage
            additional_data_str = None
            if additional_data:
                additional_data_str = json.dumps(additional_data)
            
            audit_log = AuditLog(
                user_email=user_email,
                action_type=action_type,
                action_details=action_details,
                ip_address=ip_address,
                user_agent=user_agent,
                status=status,
                resource_id=resource_id,
                additional_data=additional_data_str
            )
            
            db.add(audit_log)
            db.commit()
            
            # Also log to console for immediate visibility
            logging.info(f"AUDIT: {action_type} - {action_details} - User: {user_email} - Status: {status}")
            
        except Exception as e:
            logging.error(f"Failed to write audit log: {e}")
            # Don't raise exception to avoid breaking main functionality
            db.rollback()

    @staticmethod
    def log_login_attempt(db: Session, user_email: str, status: str, request: Request):
        AuditService.log_event(
            db=db,
            action_type="login_attempt",
            action_details=f"User login attempt - {status}",
            user_email=user_email,
            status=status,
            request=request
        )

    @staticmethod
    def log_vote_cast(db: Session, user_email: str, status: str, request: Request):
        # Log vote without revealing candidate choice for privacy
        AuditService.log_event(
            db=db,
            action_type="vote_cast",
            action_details="Vote cast in election",
            user_email=user_email,
            status=status,
            request=request
        )

    @staticmethod
    def log_admin_action(db: Session, user_email: str, action: str, details: str, request: Request):
        AuditService.log_event(
            db=db,
            action_type="admin_action",
            action_details=f"Admin action: {action} - {details}",
            user_email=user_email,
            status="success",
            request=request
        )

    @staticmethod
    def log_registration(db: Session, user_email: str, role: str, status: str, request: Request):
        AuditService.log_event(
            db=db,
            action_type="user_registration",
            action_details=f"User registration with role: {role}",
            user_email=user_email,
            status=status,
            request=request
        )

    @staticmethod
    def log_failed_auth(db: Session, user_email: str, reason: str, request: Request):
        AuditService.log_event(
            db=db,
            action_type="failed_authentication",
            action_details=f"Failed authentication: {reason}",
            user_email=user_email,
            status="failure",
            request=request
        )