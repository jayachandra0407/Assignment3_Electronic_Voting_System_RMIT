import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import (
    load_ssh_public_key, 
    load_ssh_private_key,
    load_pem_private_key
)
from typing import Union

def load_public_key_from_file(path: str):
    """Load SSH public key from file"""
    with open(path, "rb") as f:
        data = f.read()
    return load_ssh_public_key(data)

def load_private_key_from_file(path: str, password: Union[bytes, None] = None):
    """Load SSH private key from file"""
    with open(path, "rb") as f:
        data = f.read()
    return load_ssh_private_key(data, password=password)

def load_private_key_from_string(key_string: str, password: Union[bytes, None] = None):
    """Load private key from string with better error handling"""
    key_string = key_string.strip()
    
    print(f"🔑 Key string preview: {key_string[:100]}...")  # Debug
    
    # Remove any extra whitespace and ensure proper line breaks
    key_string = '\n'.join(line.strip() for line in key_string.split('\n') if line.strip())
    
    key_bytes = key_string.encode() if isinstance(key_string, str) else key_string
    
    ssh_error = None
    pem_error = None
    
    print("🔑 Trying to load SSH private key...")  # Debug
    try:
        key = load_ssh_private_key(key_bytes, password=password)
        print("✅ Successfully loaded as SSH private key")
        return key
    except Exception as e:
        ssh_error = e
        print(f"❌ SSH load failed: {str(ssh_error)[:200]}")
    
    print("🔑 Trying to load PEM private key...")  # Debug
    try:
        key = load_pem_private_key(key_bytes, password=password)
        print("✅ Successfully loaded as PEM private key")
        return key
    except Exception as e:
        pem_error = e
        print(f"❌ PEM load failed: {str(pem_error)[:200]}")
    
    # Try one more approach - ensure proper headers
    if not key_string.startswith('-----BEGIN'):
        print("🔑 Adding missing headers and trying again...")
        key_string_with_headers = f"-----BEGIN OPENSSH PRIVATE KEY-----\n{key_string}\n-----END OPENSSH PRIVATE KEY-----"
        key_bytes_with_headers = key_string_with_headers.encode()
        
        try:
            key = load_ssh_private_key(key_bytes_with_headers, password=password)
            print("✅ Successfully loaded with added headers")
            return key
        except Exception as e:
            print(f"❌ Failed even with headers: {str(e)[:200]}")
    
    # FIXED: Now both variables are defined
    raise ValueError(f"Could not load private key in any format. SSH error: {str(ssh_error)[:200]}, PEM error: {str(pem_error)[:200]}")

def encrypt_with_public_key(pubkey, plaintext: str) -> str:
    """Encrypt plaintext with RSA public key, return base64"""
    ct = pubkey.encrypt(
        plaintext.encode(),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()), 
            algorithm=hashes.SHA256(), 
            label=None
        ),
    )
    return base64.b64encode(ct).decode()

def decrypt_with_private_key(privkey, b64cipher: str) -> str:
    """Decrypt base64 ciphertext with RSA private key"""
    ct = base64.b64decode(b64cipher)
    pt = privkey.decrypt(
        ct,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()), 
            algorithm=hashes.SHA256(), 
            label=None
        ),
    )
    return pt.decode()

# ============ DIGITAL SIGNATURE FUNCTIONS ============

def sign_data(private_key, data: str) -> str:
    """
    Create a digital signature of data using RSA private key.
    Returns base64-encoded signature.
    """
    signature = private_key.sign(
        data.encode(),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode()

def verify_signature(public_key, data: str, signature_b64: str) -> bool:
    """
    Verify a digital signature using RSA public key.
    Returns True if signature is valid, False otherwise.
    """
    try:
        signature = base64.b64decode(signature_b64)
        public_key.verify(
            signature,
            data.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False