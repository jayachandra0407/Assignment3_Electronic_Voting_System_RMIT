# simple_db_check.py
import sqlite3
import os

def check_database_simple():
    print("=" * 60)
    print("SIMPLE DATABASE CHECK")
    print("=" * 60)
    
    # Check if database file exists
    db_file = "test_voting.db"
    if os.path.exists(db_file):
        print(f"✅ Database file found: {db_file}")
        print(f"📏 File size: {os.path.getsize(db_file)} bytes")
    else:
        print(f"❌ Database file NOT found: {db_file}")
        # Look for other database files
        print("Searching for other database files...")
        for file in os.listdir('.'):
            if file.endswith('.db') or file.endswith('.sqlite'):
                print(f"   Found: {file}")
        return
    
    # Connect and check tables
    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        print("\n1. ALL TABLES:")
        print("-" * 40)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        for table in tables:
            print(f"   📊 {table[0]}")
        
        print("\n2. VOTES TABLE DATA:")
        print("-" * 40)
        cursor.execute("SELECT * FROM votes;")
        votes = cursor.fetchall()
        print(f"   Total votes: {len(votes)}")
        
        for vote in votes:
            print(f"   🗳️  ID: {vote[0]}")
            print(f"      Encrypted: {vote[1][:50] if vote[1] else 'EMPTY'}...")
            print(f"      Length: {len(vote[1]) if vote[1] else 0} chars")
            print(f"      Decrypted: {vote[2]}")
            print(f"      Timestamp: {vote[3]}")
            print("   " + "-" * 30)
        
        print("\n3. VOTERS TABLE (has_voted status):")
        print("-" * 40)
        cursor.execute("SELECT name, email, has_voted FROM voters;")
        voters = cursor.fetchall()
        print(f"   Total voters: {len(voters)}")
        
        voted_count = 0
        for voter in voters:
            if voter[2]:  # has_voted is True
                voted_count += 1
                print(f"   ✅ {voter[0]} ({voter[1]}) - VOTED")
            else:
                print(f"   ❌ {voter[0]} ({voter[1]}) - NOT VOTED")
        
        print(f"\n   Total voters marked as voted: {voted_count}")
        
        print("\n4. ANALYSIS:")
        print("-" * 40)
        if len(votes) == 0 and voted_count > 0:
            print("❌ CRITICAL ISSUE: Voters are marked as voted but NO votes in database!")
            print("   The voting process is broken - votes are not being saved!")
        elif len(votes) == 0:
            print("✅ No votes in database (consistent state)")
        else:
            print(f"✅ {len(votes)} votes found in database")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Database error: {e}")

if __name__ == "__main__":
    check_database_simple()