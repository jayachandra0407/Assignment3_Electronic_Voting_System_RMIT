# backend/app/scripts/initialize_system.py
import sys
import os

# Add the parent directory to Python path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# from database import SessionLocal
# from models import Admin
# from utils import hash_password
# from security.credential_manager import CredentialManager

try:
    from database import SessionLocal
    from models import Admin
    from utils import hash_password
    from security.credential_manager import CredentialManager
except ImportError:
    # Fallback for when running as module
    from app.database import SessionLocal
    from app.models import Admin
    from app.utils import hash_password
    from app.security.credential_manager import CredentialManager

def initialize_system():
    """Initialize system with secure default credentials"""
    db = SessionLocal()
    
    try:
        credential_manager = CredentialManager()
        
        # Create secure admin account
        admin_password = credential_manager.generate_secure_password()
        
        # Check if admin already exists
        existing_admin = db.query(Admin).filter(Admin.email == "admin@voting-system.com").first()
        if not existing_admin:
            admin = Admin(
                email="admin@voting-system.com",
                requires_password_change=True
            )
            
            # Use your existing hash_password function
            admin.password_hash = hash_password(admin_password)
            
            db.add(admin)
            db.commit()
            
            print("=" * 60)
            print("SYSTEM INITIALIZATION COMPLETE")
            print("=" * 60)
            print(f"Admin email: admin@voting-system.com")
            print(f"Admin password: {admin_password}")
            print("=" * 60)
            print("WARNING: This password will not be shown again. Store it securely.")
            print("User will be forced to change password on first login.")
            print("=" * 60)
            return admin_password
        else:
            print("Admin account already exists. Skipping initialization.")
            return None
        
    except Exception as e:
        print(f"Initialization error: {e}")
        db.rollback()
        return None
    finally:
        db.close()

if __name__ == "__main__":
    initialize_system()