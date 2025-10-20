#!/usr/bin/env python3
"""
Generate SSL certificates using Python - Only if they don't exist
"""
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import os
from datetime import datetime, timedelta

def generate_ssl_certificates():
    # Check if certificates already exist
    if os.path.exists("ssl/key.pem") and os.path.exists("ssl/cert.pem"):
        print("✅ SSL certificates already exist")
        print("   Using existing certificates in ssl/ folder")
        return
    
    print("🔐 Generating SSL certificates using Python...")
    
    # Create ssl directory
    os.makedirs("ssl", exist_ok=True)
    
    # Generate private key
    print("📝 Generating RSA private key...")
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096,
        backend=default_backend()
    )
    
    # Generate public key
    public_key = private_key.public_key()
    
    # Create certificate subject
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "AU"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Victoria"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "Melbourne"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "RMIT"),
        x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "Secure Voting System"),
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    ])
    
    # Build certificate
    print("📄 Creating self-signed certificate...")
    certificate = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        public_key
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.utcnow()
    ).not_valid_after(
        datetime.utcnow() + timedelta(days=365)
    ).add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.DNSName("127.0.0.1"),
        ]),
        critical=False,
    ).sign(private_key, hashes.SHA256(), default_backend())
    
    # Write private key to file
    print("💾 Saving private key...")
    with open("ssl/key.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # Write certificate to file
    print("💾 Saving certificate...")
    with open("ssl/cert.pem", "wb") as f:
        f.write(certificate.public_bytes(serialization.Encoding.PEM))
    
    print("✅ SSL certificates generated successfully!")
    print("   📁 ssl/key.pem  (Private Key)")
    print("   📁 ssl/cert.pem (Certificate)")
    print("🔒 HTTPS will be available on:")
    print("   - Backend: https://localhost:8443")
    print("   - Frontend: https://localhost:3443")
    print("💡 These certificates are valid for 1 year and will be reused")

if __name__ == "__main__":
    generate_ssl_certificates()