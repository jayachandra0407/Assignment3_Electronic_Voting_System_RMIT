import requests
import json

BASE_URL = "http://localhost:8080"

def test_complete_jwt_system():
    print("🔐 Testing Complete JWT Authentication System\n")
    
    # Test 1: Register a voter
    print("1. Testing voter registration...")
    register_data = {
        "name": "JWT Test Voter",
        "email": "jwttest@example.com",
        "password": "SecurePass123!",
        "role": "voter"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        token = result.get('token')
        print(f"   ✅ Registration successful!")
        print(f"   Token received: {token[:50]}...")
        
        # Test 2: Get current user info
        print("\n2. Testing current user endpoint...")
        headers = {"Authorization": f"Bearer {token}"}
        me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        print(f"   Status: {me_response.status_code}")
        if me_response.status_code == 200:
            print(f"   ✅ User info: {me_response.json()}")
        
        # Test 3: Try to access admin route (should fail)
        print("\n3. Testing admin route access (should fail for voter)...")
        admin_response = requests.get(f"{BASE_URL}/admin/stats", headers=headers)
        print(f"   Status: {admin_response.status_code}")
        if admin_response.status_code == 403:
            print(f"   ✅ Correctly blocked from admin routes")
        
        # Test 4: Test login with same user
        print("\n4. Testing login with registered user...")
        login_data = {
            "email": "jwttest@example.com",
            "password": "SecurePass123!"
        }
        login_response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        print(f"   Status: {login_response.status_code}")
        if login_response.status_code == 200:
            login_result = login_response.json()
            new_token = login_result.get('token')
            print(f"   ✅ Login successful with new token: {new_token[:50]}...")
        
    else:
        print(f"   ❌ Registration failed: {response.json()}")

    # Test 5: Test admin login (if you have an admin account)
    print("\n5. Testing admin login...")
    admin_login_data = {
        "email": "admin@example.com",  # Replace with your actual admin email
        "password": "admin"  # Replace with your actual admin password
    }
    admin_login_response = requests.post(f"{BASE_URL}/auth/admin-login", json=admin_login_data)
    print(f"   Status: {admin_login_response.status_code}")
    
    if admin_login_response.status_code == 200:
        admin_result = admin_login_response.json()
        admin_token = admin_result.get('token')
        print(f"   ✅ Admin login successful!")
        
        # Test 6: Access admin routes with admin token
        print("\n6. Testing admin route access with admin token...")
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        admin_stats_response = requests.get(f"{BASE_URL}/admin/stats", headers=admin_headers)
        print(f"   Status: {admin_stats_response.status_code}")
        if admin_stats_response.status_code == 200:
            print(f"   ✅ Admin routes accessible!")
        else:
            print(f"   ❌ Admin routes blocked: {admin_stats_response.json()}")
    else:
        print(f"   ⚠️  Admin login failed (may not have admin account): {admin_login_response.json()}")

if __name__ == "__main__":
    test_complete_jwt_system()