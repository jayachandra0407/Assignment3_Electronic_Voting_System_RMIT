import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def generate_and_save_keys():
    """Generate new RSA key pairs and save them"""
    
    # Create keys directory if it doesn't exist
    os.makedirs('keys', exist_ok=True)
    
    print("🔑 Generating new RSA key pairs...")
    
    # Generate signature key pair
    print("\n📝 Generating signature keys...")
    signature_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    
    # Save signature private key in PEM format
    signature_private_pem = signature_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    with open('keys/digital_sign_private.key', 'wb') as f:
        f.write(signature_private_pem)
    print("✅ Signature private key saved")
    
    # Save signature public key
    signature_public_key = signature_private_key.public_key()
    signature_public_ssh = signature_public_key.public_bytes(
        encoding=serialization.Encoding.OpenSSH,
        format=serialization.PublicFormat.OpenSSH
    )
    
    with open('keys/digital_sign_pub.key', 'wb') as f:
        f.write(signature_public_ssh)
    print("✅ Signature public key saved")
    
    # Generate encryption key pair  
    print("\n🔒 Generating encryption keys...")
    encryption_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    
    # Save encryption private key in PEM format
    encryption_private_pem = encryption_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    with open('keys/vote_encryption_private.key', 'wb') as f:
        f.write(encryption_private_pem)
    print("✅ Encryption private key saved")
    
    # Save encryption public key
    encryption_public_key = encryption_private_key.public_key()
    encryption_public_ssh = encryption_public_key.public_bytes(
        encoding=serialization.Encoding.OpenSSH,
        format=serialization.PublicFormat.OpenSSH
    )
    
    with open('keys/vote_encryption_pub.key', 'wb') as f:
        f.write(encryption_public_ssh)
    print("✅ Encryption public key saved")
    
    print("\n🎉 All new keys generated successfully!")
    
    # Test the new keys
    print("\n🧪 Testing new keys...")
    from crypto import load_private_key_from_string
    
    # Test signature key
    with open('keys/digital_sign_private.key', 'r') as f:
        sig_key_content = f.read()
    try:
        sig_key = load_private_key_from_string(sig_key_content)
        print("✅ New signature key loads successfully!")
    except Exception as e:
        print(f"❌ New signature key error: {e}")
    
    # Test encryption key
    with open('keys/vote_encryption_private.key', 'r') as f:
        enc_key_content = f.read()
    try:
        enc_key = load_private_key_from_string(enc_key_content)
        print("✅ New encryption key loads successfully!")
    except Exception as e:
        print(f"❌ New encryption key error: {e}")

if __name__ == "__main__":
    generate_and_save_keys()
