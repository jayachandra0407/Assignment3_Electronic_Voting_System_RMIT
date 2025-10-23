#!/usr/bin/env python3
import os
import subprocess
import time
import sys

def wait_for_database():
    """Wait for database to be ready"""
    print("⏳ Waiting for database to be ready...")
    max_attempts = 30
    for attempt in range(max_attempts):
        try:
            # Try to import and test database connection
            from app.database import engine
            with engine.connect() as conn:
                print("✅ Database connection successful!")
                return True
        except Exception as e:
            if attempt < max_attempts - 1:
                print(f"⏳ Database not ready yet ({attempt + 1}/{max_attempts}): {e}")
                time.sleep(2)
            else:
                print(f"❌ Could not connect to database after {max_attempts} attempts")
                return False
    return False

def main():
    # Wait for database first
    if not wait_for_database():
        sys.exit(1)
    
    ssl_enabled = os.getenv("SSL_ENABLED", "true").lower() == "true"
    
    if ssl_enabled:
        # Run HTTPS server
        ssl_cert_path = os.getenv("SSL_CERT_PATH", "/app/ssl/cert.pem")
        ssl_key_path = os.getenv("SSL_KEY_PATH", "/app/ssl/key.pem")
        
        print(f"🔐 Starting HTTPS server on port 8443...")
        cmd = [
            "python", "-m", "uvicorn", "app.main:app",
            "--host", "0.0.0.0", 
            "--port", "8443",
            "--ssl-certfile", ssl_cert_path,
            "--ssl-keyfile", ssl_key_path,
            "--log-level", "info"
        ]
    else:
        # Run HTTP server
        print(f"🚀 Starting HTTP server on port 8000...")
        cmd = [
            "python", "-m", "uvicorn", "app.main:app",
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--log-level", "info"
        ]
    
    # Start the server
    subprocess.run(cmd)

if __name__ == "__main__":
    main()