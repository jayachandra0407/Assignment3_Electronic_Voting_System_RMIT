# check_db_fixed.py
import sqlite3
import sys

def check_database():
    try:
        # Connect to the database
        conn = sqlite3.connect('test_voting.db')
        cursor = conn.cursor()
        
        print("=" * 60)
        print("DATABASE INSPECTION - VOTING SYSTEM")
        print("=" * 60)
        
        # Check votes table structure again
        print("\n1. VOTES TABLE STRUCTURE (Detailed):")
        print("-" * 40)
        cursor.execute("PRAGMA table_info(votes);")
        columns = cursor.fetchall()
        for col in columns:
            print(f"   📋 {col}")
        
        # Check votes data with correct columns
        print("\n2. VOTES DATA:")
        print("-" * 40)
        cursor.execute("SELECT * FROM votes;")
        votes = cursor.fetchall()
        
        if not votes:
            print("   ❌ No votes found in the database!")
        else:
            for vote in votes:
                print(f"   🗳️  Full vote record: {vote}")
                print(f"      ID: {vote[0]}")
                print(f"      Encrypted Length: {len(vote[1]) if vote[1] else 0} characters")
                print(f"      Encrypted Preview: {vote[1][:50] if vote[1] else 'EMPTY'}")
                print(f"      Decrypted: {vote[2]}")
                print(f"      Timestamp: {vote[3]}")
                print("   " + "-" * 40)
        
        # Check the actual encrypted content
        print("\n3. ENCRYPTED VOTE ANALYSIS:")
        print("-" * 40)
        if votes:
            encrypted_vote = votes[0][1]  # First vote's encrypted content
            if encrypted_vote:
                print(f"   🔍 First 100 chars: {encrypted_vote[:100]}")
                print(f"   📏 Total length: {len(encrypted_vote)}")
                print(f"   📊 Looks like base64: {'Yes' if all(c.isalnum() or c in '+/=' for c in encrypted_vote) else 'No'}")
            else:
                print("   ❌ Encrypted vote is EMPTY or NULL!")
        
        # Check decrypted_votes
        print("\n4. DECRYPTED VOTES TABLE:")
        print("-" * 40)
        cursor.execute("PRAGMA table_info(decrypted_votes);")
        decrypted_cols = cursor.fetchall()
        print("   Structure:")
        for col in decrypted_cols:
            print(f"      {col}")
        
        cursor.execute("SELECT * FROM decrypted_votes;")
        decrypted_votes = cursor.fetchall()
        print(f"   Total decrypted votes: {len(decrypted_votes)}")
        
        conn.close()
        print("\n" + "=" * 60)
        print("✅ Database check completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_database()