import requests
import warnings

# Disable SSL warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

BASE_URL = "https://localhost:8443"

def test_end_election():
    """Test ending the election directly"""
    print("🎯 Testing Election Endpoint\n")
    
    # First, check current election status
    print("1. Checking current election status...")
    try:
        status_response = requests.get(
            f"{BASE_URL}/admin/election-status",
            verify=False
        )
        print(f"   Status: {status_response.status_code}")
        if status_response.status_code == 200:
            status_data = status_response.json()
            print(f"   ✅ Election ended: {status_data.get('election_ended')}")
            print(f"   ✅ Results announced: {status_data.get('results_announced')}")
            print(f"   ✅ Can end info: {status_data.get('can_end_info')}")
        else:
            print(f"   ❌ Failed to get status: {status_response.json()}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Try to end election (you'll need to provide your actual private key)
    print("\n2. Attempting to end election...")
    
    # You need to provide your DIGITAL SIGNATURE private key here
    # This is from your generate_keys.py - the digital_sign_private.key file
    signature_private_key = """PASTE YOUR DIGITAL SIGNATURE PRIVATE KEY HERE"""
    
    end_election_data = {
        "signature_private_key": signature_private_key
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/admin/end-election",
            json=end_election_data,
            verify=False
        )
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Election ended successfully!")
            print(f"   Message: {result.get('message')}")
            print(f"   Election hash: {result.get('election_hash', '')[:50]}...")
            print(f"   Signature: {result.get('signature', '')[:50]}...")
        else:
            print(f"   ❌ Failed to end election: {response.json()}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_end_election()
    