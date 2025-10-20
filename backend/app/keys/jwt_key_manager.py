"""
JWT Key Manager - Load and manage JWT signing keys
"""

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import os

def load_jwt_keys():
    """
    Load JWT RSA keys from PEM files
    Returns: (private_key_str, public_key_str) as strings
    """
    keys_dir = "backend/app/keys"
    
    try:
        with open(os.path.join(keys_dir, "jwt_private.pem"), 'r') as f:
            private_key_str = f.read()
        with open(os.path.join(keys_dir, "jwt_public.pem"), 'r') as f:
            public_key_str = f.read()
        return private_key_str, public_key_str
    except FileNotFoundError as e:
        raise FileNotFoundError(
            "JWT key files not found. Please run generate_jwt_keys.py first"
        ) from e

def get_jwt_signing_key():
    """
    Get private key object for signing JWT tokens
    """
    private_key_str, _ = load_jwt_keys()
    
    private_key = serialization.load_pem_private_key(
        private_key_str.encode(),
        password=None,
        backend=default_backend()
    )
    return private_key

def get_jwt_verification_key():
    """
    Get public key object for verifying JWT tokens
    """
    _, public_key_str = load_jwt_keys()
    
    public_key = serialization.load_pem_public_key(
        public_key_str.encode(),
        backend=default_backend()
    )
    return public_key

def jwt_keys_exist():
    """Check if JWT key files exist"""
    keys_dir = "backend/app/keys"
    return (os.path.exists(os.path.join(keys_dir, "jwt_private.pem")) and 
            os.path.exists(os.path.join(keys_dir, "jwt_public.pem")))