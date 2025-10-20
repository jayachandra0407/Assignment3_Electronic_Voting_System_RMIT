import sqlite3
from passlib.context import CryptContext

# Use the same bcrypt configuration as your utils.py
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_admin_bcrypt():
    """Create admin using bcrypt hashing"""
    db_path = "test_voting.db"
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    admin_email = "admin@example.com"
    admin_password = "AdminSecurePass123!"
    
    # Use bcrypt hashing (same as your utils.py)
    hashed_password = pwd_context.hash(admin_password)
    
    print(f"Email: {admin_email}")
    print(f"Password: {admin_password}")
    print(f"Bcrypt Hash: {hashed_password}")
    
    # Delete existing admin if any
    cursor.execute("DELETE FROM admin WHERE email = ?", (admin_email,))
    
    # Insert new admin
    cursor.execute(
        "INSERT INTO admin (email, password_hash, requires_password_change) VALUES (?, ?, ?)",
        (admin_email, hashed_password, 0)
    )
    
    conn.commit()
    conn.close()
    
    print("✅ Admin account created with bcrypt hashing!")

if __name__ == "__main__":
    create_admin_bcrypt()