import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_authentication():
    print("🔐 Testing JWT Authentication System\n")
    
    # Test 1: Login
    print("1. Testing login...")
    login_data = {
        "user_id": "testuser123",
        "password": "testpass"
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        token = result.get('token')
        print(f"   ✅ Login successful!")
        print(f"   Token: {token[:50]}...")
        print(f"   User: {result.get('user')}")
        
        # Test 2: Verify token
        print("\n2. Testing token verification...")
        verify_response = requests.post(f"{BASE_URL}/verify-token", json={"token": token})
        print(f"   Status: {verify_response.status_code}")
        print(f"   Response: {verify_response.json()}")
        
        # Test 3: Access protected route
        print("\n3. Testing protected route...")
        headers = {"Authorization": f"Bearer {token}"}
        protected_response = requests.get(f"{BASE_URL}/protected", headers=headers)
        print(f"   Status: {protected_response.status_code}")
        print(f"   Response: {protected_response.json()}")
        
        # Test 4: Get current user
        print("\n4. Testing current user endpoint...")
        me_response = requests.get(f"{BASE_URL}/me", headers=headers)
        print(f"   Status: {me_response.status_code}")
        print(f"   Response: {me_response.json()}")
        
    else:
        print(f"   ❌ Login failed: {response.json()}")

if __name__ == "__main__":
    test_authentication()