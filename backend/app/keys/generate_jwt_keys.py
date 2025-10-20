#!/usr/bin/env python3
"""
Generate RSA key pair specifically for JWT token signing/verification
"""

from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import os

def generate_jwt_keys():
    """Generate RSA key pair for JWT tokens"""
    
    output_dir = "backend/app/keys"
    os.makedirs(output_dir, exist_ok=True)

    print("🔐 Generating JWT RSA key pair...")
    
    # Generate JWT private key
    jwt_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    jwt_public_key = jwt_private_key.public_key()

    # Save JWT private key (PEM format)
    jwt_private_pem = jwt_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    jwt_private_path = os.path.join(output_dir, "jwt_private.pem")
    with open(jwt_private_path, "wb") as f:
        f.write(jwt_private_pem)

    # Save JWT public key (PEM format)
    jwt_public_pem = jwt_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    jwt_public_path = os.path.join(output_dir, "jwt_public.pem")
    with open(jwt_public_path, "wb") as f:
        f.write(jwt_public_pem)

    print(f"   ✅ JWT Private Key: {jwt_private_path}")
    print(f"   ✅ JWT Public Key: {jwt_public_path}")

    # Set secure permissions
    try:
        os.chmod(jwt_private_path, 0o600)
    except:
        pass

    print("\n🎉 JWT keys generated successfully!")
    print("   These keys will be used for signing and verifying JWT tokens")
    
    return {
        "jwt_private": jwt_private_path,
        "jwt_public": jwt_public_path
    }

if __name__ == "__main__":
    generate_jwt_keys()