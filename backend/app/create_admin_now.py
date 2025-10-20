import sqlite3
import hashlib
import os

def create_admin_account():
    """Create an admin account directly in database"""
    db_path = "test_voting.db"
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    admin_email = "admin@example.com"
    admin_password = "AdminSecurePass123!"
    
    # Hash the password
    hashed_password = hashlib.sha256(admin_password.encode()).hexdigest()
    
    # Insert admin account
    cursor.execute(
        "INSERT OR IGNORE INTO admin (email, password_hash, requires_password_change) VALUES (?, ?, ?)",
        (admin_email, hashed_password, 0)
    )
    
    conn.commit()
    conn.close()
    
    print("✅ Admin account created!")
    print(f"Email: {admin_email}")
    print(f"Password: {admin_password}")

if __name__ == "__main__":
    create_admin_account()