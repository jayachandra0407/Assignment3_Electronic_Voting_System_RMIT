# backend/app/security/auth_service.py
import logging
from typing import Optional, Dict, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

class AuthenticationService:
    def __init__(self, db_session: Session, max_attempts: int = 5, lockout_minutes: int = 15):
        from security.credential_manager import CredentialManager
        self.credential_manager = CredentialManager()
        self.db = db_session
        self.failed_attempts: Dict[str, Dict] = {}
        self.max_attempts = max_attempts
        self.lockout_duration = timedelta(minutes=lockout_minutes)
        self.force_password_change = True
        self.logger = logging.getLogger(__name__)

    def authenticate_user(self, email: str, password: str, user_type: str = "voter") -> Tuple[bool, str, Optional[str]]:
        """Authenticate user with security checks"""

        print(f"DEBUG: Starting authentication for {email} as {user_type}")

        # Check for default credentials
        if self.credential_manager.is_default_credential(email, password):
            print(f"DEBUG: Default credentials detected for {email}")
            self._log_security_event(
                "SECURITY_ALERT",
                f"Attempt to use default credentials for {user_type}: {email}",
                "HIGH",
                email
            )
            return False, "Default credentials are not allowed", None

        # Check account lockout
        if self._is_account_locked(email):
            remaining_time = self._get_remaining_lockout_time(email)
            return False, f"Account temporarily locked. Try again in {remaining_time}", None

        # Get user based on type
        user = self._get_user_by_type(email, user_type)
        print(f"DEBUG: User found: {user is not None}")

        # For voter login, also check candidate table
        if not user and user_type == "voter":
            user = self._get_user_by_type(email, "candidate")
            print(f"DEBUG: Candidate user found: {user is not None}")

        # Use your existing verify_password function
        if not user:
            print(f"DEBUG: No user found for {email}")
            self._handle_failed_attempt(email)
            return False, "Invalid credentials", None

        print(f"DEBUG: User type: {type(user).__name__}")
        print(f"DEBUG: Stored hash: {user.password_hash}")

        password_valid = self._verify_user_password(user, password)
        print(f"DEBUG: Password verification result: {password_valid}")

        if not password_valid:
            print(f"DEBUG: Password verification failed for {email}")
            self._handle_failed_attempt(email)
            if user:
                self._increment_failed_attempts(user)
            return False, "Invalid credentials", None

        # Check if password change required
        if self.force_password_change and getattr(user, 'requires_password_change', False):
            return True, "Password change required", "change_password"

        # Reset failed attempts on successful login
        self._reset_failed_attempts(email)
        self._reset_user_failed_attempts(user)

        self._log_security_event(
            "AUTH_SUCCESS",
            f"Successful authentication for user: {email}",
            "LOW",
            email
        )

        return True, "Authentication successful", "success"

    def _get_user_by_type(self, email: str, user_type: str):
        """Get user by type and email"""
        if user_type == "voter":
            import models
            return self.db.query(models.Voter).filter(models.Voter.email == email).first()
        elif user_type == "candidate":
            import models
            return self.db.query(models.Candidate).filter(models.Candidate.email == email).first()
        elif user_type == "admin":
            import models
            return self.db.query(models.Admin).filter(models.Admin.email == email).first()
        return None

    def _verify_user_password(self, user, password: str) -> bool:
        """Verify user password using your existing verify_password function"""
        try:
            from app.utils import verify_password
            print(f"DEBUG: Verifying password for user {user.email}")
            result = verify_password(password, user.password_hash)
            print(f"DEBUG: Password verification completed: {result}")
            return result
        except Exception as e:
            print(f"DEBUG: Password verification error: {e}")
            return False

    def _increment_failed_attempts(self, user):
        """Increment failed login attempts for user"""
        if hasattr(user, 'failed_login_attempts'):
            user.failed_login_attempts += 1
            self.db.commit()

    def _reset_user_failed_attempts(self, user):
        """Reset failed login attempts for user"""
        if hasattr(user, 'failed_login_attempts'):
            user.failed_login_attempts = 0
            self.db.commit()

    def _handle_failed_attempt(self, email: str):
        """Handle failed authentication attempt"""
        if email not in self.failed_attempts:
            self.failed_attempts[email] = {
                'count': 0,
                'first_attempt': datetime.now()
            }

        self.failed_attempts[email]['count'] += 1
        self.failed_attempts[email]['last_attempt'] = datetime.now()

        self._log_security_event(
            "AUTH_FAILURE",
            f"Failed authentication attempt for user: {email}. "
            f"Attempt {self.failed_attempts[email]['count']} of {self.max_attempts}",
            "MEDIUM",
            email
        )

        if self.failed_attempts[email]['count'] >= self.max_attempts:
            self._lock_account(email)

    def _lock_account(self, email: str):
        """Lock account due to too many failed attempts"""
        self.failed_attempts[email]['locked_until'] = (
            datetime.now() + self.lockout_duration
        )

        self._log_security_event(
            "ACCOUNT_LOCKED",
            f"Account locked due to too many failed attempts: {email}",
            "HIGH",
            email
        )

    def _is_account_locked(self, email: str) -> bool:
        """Check if account is currently locked"""
        if email not in self.failed_attempts:
            return False

        user_attempts = self.failed_attempts[email]
        if 'locked_until' not in user_attempts:
            return False

        if datetime.now() < user_attempts['locked_until']:
            return True
        else:
            # Lockout period expired
            del self.failed_attempts[email]
            return False

    def _get_remaining_lockout_time(self, email: str) -> str:
        """Get remaining lockout time in minutes"""
        if email in self.failed_attempts and 'locked_until' in self.failed_attempts[email]:
            remaining = self.failed_attempts[email]['locked_until'] - datetime.now()
            return f"{int(remaining.total_seconds() / 60)} minutes"
        return "0 minutes"

    def _reset_failed_attempts(self, email: str):
        """Reset failed attempts counter"""
        if email in self.failed_attempts:
            del self.failed_attempts[email]

    def _log_security_event(self, event_type: str, message: str, severity: str, email: str):
        """Log security events"""
        self.logger.warning(
            f"SECURITY_EVENT - {event_type} - {severity} - User: {email} - {message}"
        )