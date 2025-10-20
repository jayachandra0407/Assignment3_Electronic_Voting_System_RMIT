# check_db.py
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
        
        # Check all tables
        print("\n1. ALL TABLES IN DATABASE:")
        print("-" * 30)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        for table in tables:
            print(f"   📊 {table[0]}")
        
        # Check votes table structure
        print("\n2. VOTES TABLE STRUCTURE:")
        print("-" * 30)
        cursor.execute("PRAGMA table_info(votes);")
        columns = cursor.fetchall()
        for col in columns:
            print(f"   📋 {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULLABLE'}")
        
        # Check votes data
        print("\n3. VOTES DATA:")
        print("-" * 30)
        cursor.execute("""
            SELECT 
                id,
                voter_id,
                length(encrypted_vote) as enc_length,
                substr(encrypted_vote, 1, 50) as enc_preview,
                decrypted,
                created_at
            FROM votes;
        """)
        votes = cursor.fetchall()
        
        if not votes:
            print("   ❌ No votes found in the database!")
        else:
            for vote in votes:
                print(f"   🗳️  Vote ID: {vote[0]}")
                print(f"      Voter ID: {vote[1]}")
                print(f"      Encrypted Length: {vote[2]} characters")
                print(f"      Encrypted Preview: {vote[3]}")
                print(f"      Decrypted: {vote[4]}")
                print(f"      Created: {vote[5]}")
                print("   " + "-" * 40)
        
        # Check decrypted_votes table
        print("\n4. DECRYPTED VOTES:")
        print("-" * 30)
        cursor.execute("SELECT COUNT(*) FROM decrypted_votes;")
        decrypted_count = cursor.fetchone()[0]
        print(f"   🔓 Total decrypted votes: {decrypted_count}")
        
        if decrypted_count > 0:
            cursor.execute("SELECT * FROM decrypted_votes LIMIT 5;")
            decrypted = cursor.fetchall()
            for dv in decrypted:
                print(f"      Vote ID: {dv[1]}, Candidate ID: {dv[2]}")
        
        # Check results table
        print("\n5. ELECTION RESULTS:")
        print("-" * 30)
        cursor.execute("SELECT candidate_id, vote_count FROM results;")
        results = cursor.fetchall()
        if results:
            for result in results:
                print(f"   📈 Candidate {result[0]}: {result[1]} votes")
        else:
            print("   ❌ No results calculated yet")
        
        conn.close()
        print("\n" + "=" * 60)
        print("✅ Database check completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_database()