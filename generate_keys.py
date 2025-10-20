#!/usr/bin/env python3
"""
Generate TWO RSA key pairs for the voting system:
1. Vote Encryption Keys (encrypt/decrypt votes)
2. Digital Signature Keys (sign/verify election results)
"""

from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import os

def generate_keys():
    """Generate both encryption and signature key pairs"""
    
    output_dir = "backend/app/keys"
    os.makedirs(output_dir, exist_ok=True)
    
    print("🔐 Generating RSA key pairs for voting system...\n")
    
    # ============ VOTE ENCRYPTION KEYS ============
    print("1️⃣ Generating Vote Encryption Keys...")
    
    vote_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    vote_public_key = vote_private_key.public_key()
    
    # Save vote encryption private key
    vote_private_pem = vote_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.OpenSSH,
        encryption_algorithm=serialization.NoEncryption()
    )
    vote_private_path = os.path.join(output_dir, "vote_encryption_private.key")
    with open(vote_private_path, "wb") as f:
        f.write(vote_private_pem)
    
    # Save vote encryption public key
    vote_public_ssh = vote_public_key.public_bytes(
        encoding=serialization.Encoding.OpenSSH,
        format=serialization.PublicFormat.OpenSSH
    )
    vote_public_path = os.path.join(output_dir, "vote_encryption_pub.key")
    with open(vote_public_path, "wb") as f:
        f.write(vote_public_ssh)
    
    print(f"   ✅ Vote Encryption Private Key: {vote_private_path}")
    print(f"   ✅ Vote Encryption Public Key: {vote_public_path}\n")
    
    # ============ DIGITAL SIGNATURE KEYS ============
    print("2️⃣ Generating Digital Signature Keys...")
    
    sign_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    sign_public_key = sign_private_key.public_key()
    
    # Save signature private key
    sign_private_pem = sign_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.OpenSSH,
        encryption_algorithm=serialization.NoEncryption()
    )
    sign_private_path = os.path.join(output_dir, "digital_sign_private.key")
    with open(sign_private_path, "wb") as f:
        f.write(sign_private_pem)
    
    # Save signature public key
    sign_public_ssh = sign_public_key.public_bytes(
        encoding=serialization.Encoding.OpenSSH,
        format=serialization.PublicFormat.OpenSSH
    )
    sign_public_path = os.path.join(output_dir, "digital_sign_pub.key")
    with open(sign_public_path, "wb") as f:
        f.write(sign_public_ssh)
    
    print(f"   ✅ Digital Signature Private Key: {sign_private_path}")
    print(f"   ✅ Digital Signature Public Key: {sign_public_path}\n")
    
    # Set permissions
    try:
        os.chmod(vote_private_path, 0o600)
        os.chmod(sign_private_path, 0o600)
    except:
        pass
    
    print("=" * 70)
    print("⚠️  IMPORTANT SECURITY NOTES:")
    print("=" * 70)
    print("1. Keep BOTH private keys SECURE - never share them!")
    print("2. Vote Encryption Private Key: Used to decrypt votes")
    print("3. Digital Signature Private Key: Used to sign election results")
    print("4. Public keys can be shared - they verify signatures")
    print("5. Back up BOTH private keys in a secure location")
    print("=" * 70)
    print()
    print("📋 Next Steps:")
    print("   1. Keys are ready in backend/app/keys/")
    print("   2. Run: docker-compose down -v")
    print("   3. Run: docker-compose up --build")
    print("   4. Move private keys to keystore container (see KEYSTORE_SETUP.md)")
    print()
    
    return {
        "vote_private": vote_private_path,
        "vote_public": vote_public_path,
        "sign_private": sign_private_path,
        "sign_public": sign_public_path
    }


if __name__ == "__main__":
    generate_keys()