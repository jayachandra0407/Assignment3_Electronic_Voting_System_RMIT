import requests
import json
import warnings

# Disable SSL warnings for self-signed certificates
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

BASE_URL = "https://localhost:8443"

def test_jwt_https_system():
    print("🔐 Testing JWT Authentication with HTTPS\n")
    
    # Test 1: Register a voter
    print("1. Testing voter registration...")
    register_data = {
        "name": "HTTPS Test Voter",
        "email": "https_test@example.com",
        "password": "SecurePass123!",
        "role": "voter"
    }
    
    try:
        # Use verify=False for self-signed certificates
        response = requests.post(
            f"{BASE_URL}/auth/register", 
            json=register_data,
            verify=False
        )
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get('token')
            user_data = result.get('user', {})
            
            print(f"   ✅ Registration successful!")
            print(f"   Token received: {token[:50]}...")
            print(f"   User role: {user_data.get('role', 'N/A')}")
            print(f"   User email: {user_data.get('email', 'N/A')}")
            
            # Test 2: Get current user info
            print("\n2. Testing current user endpoint...")
            headers = {"Authorization": f"Bearer {token}"}
            me_response = requests.get(
                f"{BASE_URL}/auth/me", 
                headers=headers,
                verify=False
            )
            print(f"   Status: {me_response.status_code}")
            if me_response.status_code == 200:
                me_data = me_response.json()
                print(f"   ✅ User info retrieved successfully")
                print(f"   Current user email: {me_data.get('user', {}).get('email', 'N/A')}")
            else:
                print(f"   ❌ Failed to get user info: {me_response.json()}")
            
            # Test 3: Try to access admin route (should fail for voter)
            print("\n3. Testing admin route access (should fail for voter)...")
            admin_response = requests.get(
                f"{BASE_URL}/admin/stats", 
                headers=headers,
                verify=False
            )
            print(f"   Status: {admin_response.status_code}")
            if admin_response.status_code == 403:
                print(f"   ✅ Correctly blocked from admin routes (voter role)")
            elif admin_response.status_code == 401:
                print(f"   ✅ Correctly blocked (unauthorized)")
            else:
                print(f"   Response: {admin_response.json()}")
                
        else:
            print(f"   ❌ Registration failed: {response.json()}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        print(f"   Detailed error: {traceback.format_exc()}")

def create_admin_account():
    """Create an admin account for testing"""
    print("\n🔧 Creating admin account for testing...")
    
    admin_data = {
        "name": "System Administrator",
        "email": "admin@example.com",
        "password": "AdminSecurePass123!",
        "role": "admin"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=admin_data,
            verify=False
        )
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Admin account created successfully!")
            print(f"   Admin email: {result.get('user', {}).get('email')}")
            return result.get('token')
        else:
            print(f"   ❌ Admin creation failed: {response.json()}")
            return None
            
    except Exception as e:
        print(f"   ❌ Error creating admin: {e}")
        return None

def test_admin_login():
    """Test admin login functionality"""
    print("\n4. Testing admin login...")
    
    admin_login_data = {
        "email": "admin@example.com",
        "password": "AdminSecurePass123!"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/admin-login",
            json=admin_login_data,
            verify=False
        )
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            admin_token = result.get('token')
            print(f"   ✅ Admin login successful!")
            print(f"   Admin token: {admin_token[:50]}...")
            
            # Test admin routes
            print("\n5. Testing admin routes with admin token...")
            headers = {"Authorization": f"Bearer {admin_token}"}
            
            # Test stats endpoint
            stats_response = requests.get(
                f"{BASE_URL}/admin/stats",
                headers=headers,
                verify=False
            )
            print(f"   Admin stats status: {stats_response.status_code}")
            if stats_response.status_code == 200:
                stats_data = stats_response.json()
                print(f"   ✅ Admin routes accessible!")
                print(f"   Total votes: {stats_data.get('total_votes', 'N/A')}")
                print(f"   Total voters: {stats_data.get('total_voters', 'N/A')}")
                print(f"   Total candidates: {stats_data.get('total_candidates', 'N/A')}")
            else:
                print(f"   ❌ Admin stats failed: {stats_response.json()}")
                
            # Test election status
            status_response = requests.get(
                f"{BASE_URL}/admin/election-status",
                headers=headers,
                verify=False
            )
            print(f"   Election status: {status_response.status_code}")
            if status_response.status_code == 200:
                status_data = status_response.json()
                print(f"   Election ended: {status_data.get('election_ended')}")
                print(f"   Results announced: {status_data.get('results_announced')}")
                
        else:
            print(f"   ❌ Admin login failed: {response.json()}")
            
    except Exception as e:
        print(f"   ❌ Error testing admin login: {e}")

if __name__ == "__main__":
    test_jwt_https_system()
    
    # Try to create admin account if login fails
    admin_token = create_admin_account()
    if admin_token:
        print(f"\n🎉 Admin account created! You can now login with:")
        print(f"   Email: admin@example.com")
        print(f"   Password: AdminSecurePass123!")
    
    test_admin_login()