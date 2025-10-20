# backend/app/scripts/initialize_simple.py
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security.credential_manager import CredentialManager
from utils import hash_password

def initialize_simple():
    """Simple initialization that just generates secure credentials"""
    try:
        credential_manager = CredentialManager()
        
        # Generate secure admin password
        admin_password = credential_manager.generate_secure_password()
        
        # Hash it (so you can manually add to database if needed)
        hashed_password = hash_password(admin_password)
        
        print("=" * 60)
        print("SECURE CREDENTIALS GENERATED")
        print("=" * 60)
        print(f"Admin email: admin@voting-system.com")
        print(f"Admin password: {admin_password}")
        print(f"Hashed password: {hashed_password}")
        print("=" * 60)
        print("INSTRUCTIONS:")
        print("1. Save these credentials securely")
        print("2. Add this admin user to your database manually if needed")
        print("3. User will be forced to change password on first login")
        print("=" * 60)
        
        return admin_password
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    initialize_simple()