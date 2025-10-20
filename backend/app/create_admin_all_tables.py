import sqlite3
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_admin_all_tables():
    """Create admin account in all user tables"""
    db_path = "test_voting.db"
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    admin_email = "admin@example.com"
    admin_password = "AdminSecurePass123!"
    hashed_password = pwd_context.hash(admin_password)
    
    print("Creating admin account in all tables...")
    
    # 1. Create in admin table
    cursor.execute("DELETE FROM admin WHERE email = ?", (admin_email,))
    cursor.execute(
        "INSERT INTO admin (email, password_hash, requires_password_change) VALUES (?, ?, ?)",
        (admin_email, hashed_password, 0)
    )
    print("✅ Added to admin table")
    
    # 2. Also create in voter table (some systems check both)
    cursor.execute("DELETE FROM voter WHERE email = ?", (admin_email,))
    cursor.execute(
        "INSERT INTO voter (name, email, password_hash, has_voted, requires_password_change) VALUES (?, ?, ?, ?, ?)",
        ("System Admin", admin_email, hashed_password, False, 0)
    )
    print("✅ Added to voter table")
    
    conn.commit()
    conn.close()
    
    print(f"\nAdmin credentials:")
    print(f"Email: {admin_email}")
    print(f"Password: {admin_password}")

if __name__ == "__main__":
    create_admin_all_tables()