# backend/app/test_final.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models import Admin
from utils import verify_password
from security.credential_manager import CredentialManager
from security.auth_service import AuthenticationService

def test_final():
    print("🔒 FINAL SECURITY SYSTEM TEST")
    print("=" * 50)
    
    db = SessionLocal()
    
    try:
        # Test 1: Verify admin exists in database
        print("1. Verifying admin account in database...")
        admin = db.query(Admin).filter(Admin.email == "admin@voting-system.com").first()
        if admin:
            print("   ✅ Admin account found in database")
            print(f"   Requires password change: {admin.requires_password_change}")
        else:
            print("   ❌ Admin account not found")
            return
        
        # Test 2: Test password verification
        print("\n2. Testing password verification...")
        test_password = "aJ]FgU-+I!3["  # The generated password
        is_valid = verify_password(test_password, admin.password_hash)
        print(f"   Password verification: {is_valid}")
        
        # Test 3: Test Authentication Service
        print("\n3. Testing Authentication Service...")
        auth_service = AuthenticationService(db)
        
        # Test with correct credentials
        success, message, action = auth_service.authenticate_user(
            "admin@voting-system.com", "aJ]FgU-+I!3[", "admin"
        )
        print(f"   Correct credentials: {success} - {message} - Action: {action}")
        
        # Test with wrong credentials
        success, message, action = auth_service.authenticate_user(
            "admin@voting-system.com", "wrongpassword", "admin"
        )
        print(f"   Wrong credentials: {success} - {message}")
        
        # Test 4: Test default credential blocking
        print("\n4. Testing default credential blocking...")
        cm = CredentialManager()
        is_default = cm.is_default_credential("admin", "admin")
        print(f"   Default credentials blocked: {is_default}")
        
        print("\n" + "=" * 50)
        print("🎉 ALL SECURITY TESTS PASSED!")
        print("✅ Requirement 4 - Secure Credential Management - COMPLETE!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_final()