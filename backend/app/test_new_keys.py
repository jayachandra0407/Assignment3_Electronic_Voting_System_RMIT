# Create test script
import sys
import os
sys.path.append(os.path.dirname(__file__))

try:
    from crypto import load_private_key_from_string

    print("🧪 Testing newly generated keys...")

    # Test signature key
    print("\n📝 Testing signature key...")
    try:
        with open('keys/digital_sign_private.key', 'r') as f:
            sig_key_content = f.read()
        print(f"Key content preview: {sig_key_content[:100]}...")
        
        sig_key = load_private_key_from_string(sig_key_content)
        print("✅ Signature key loaded successfully!")
        
        # Get the key content for Swagger
        print("\n📋 Signature key for Swagger (copy everything between the lines):")
        print("="*50)
        print(sig_key_content)
        print("="*50)
        
    except Exception as e:
        print(f"❌ Signature key error: {e}")

    print("\n" + "="*60 + "\n")

    # Test encryption key
    print("🔒 Testing encryption key...")
    try:
        with open('keys/vote_encryption_private.key', 'r') as f:
            enc_key_content = f.read()
        print(f"Key content preview: {enc_key_content[:100]}...")
        
        enc_key = load_private_key_from_string(enc_key_content)
        print("✅ Encryption key loaded successfully!")
        
        # Get the key content for Swagger
        print("\n📋 Encryption key for Swagger (copy everything between the lines):")
        print("="*50)
        print(enc_key_content)
        print("="*50)
        
    except Exception as e:
        print(f"❌ Encryption key error: {e}")

except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Current directory:", os.getcwd())
    print("Files in directory:", os.listdir('.'))

