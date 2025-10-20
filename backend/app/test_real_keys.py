import sys
import os

sys.path.append(os.path.dirname(__file__))

try:
    from crypto import load_private_key_from_string
    
    # Test with signature private key (note the correct filename)
    print("🔑 Testing with digital_sign_private.key...")
    try:
        with open('keys/digital_sign_private.key', 'r') as f:
            sig_key_content = f.read()
        print(f"Key content length: {len(sig_key_content)}")
        print(f"First 200 chars: {sig_key_content[:200]}")
        
        sig_key = load_private_key_from_string(sig_key_content)
        print("✅ Signature key loaded successfully!")
    except Exception as e:
        print(f"❌ Signature key error: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # Test with encryption private key (note the correct filename)  
    print("🔑 Testing with vote_encryption_private.key...")
    try:
        with open('keys/vote_encryption_private.key', 'r') as f:
            enc_key_content = f.read()
        print(f"Key content length: {len(enc_key_content)}")
        print(f"First 200 chars: {enc_key_content[:200]}")
        
        enc_key = load_private_key_from_string(enc_key_content)
        print("✅ Encryption key loaded successfully!")
    except Exception as e:
        print(f"❌ Encryption key error: {e}")

except Exception as e:
    print(f"❌ General error: {e}")
    import traceback
    traceback.print_exc()


