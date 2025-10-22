#!/usr/bin/env python3
"""
SSL Server for FastAPI - Supports both HTTP and HTTPS
"""
import os
import time
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def wait_for_database():
    """Wait for database to become available"""
    db_url = os.getenv("DATABASE_URL", "mysql+pymysql://votinguser:votingpass@db:3306/votingdb")

    max_retries = 10
    retry_interval = 3

    logger.info(f"Waiting for database at {db_url}...")
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Database connection attempt {attempt + 1}/{max_retries}...")
            engine = create_engine(db_url, pool_pre_ping=True, connect_args={"connect_timeout": 10})
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                logger.info("✅ Database connection successful!")
                return True
        except OperationalError as e:
            logger.warning(f"Database connection failed: {e}")
            if attempt < max_retries - 1:
                logger.info(f"Waiting {retry_interval} seconds before retry...")
                time.sleep(retry_interval)
            else:
                logger.error("❌ All database connection attempts failed")
                return False

def start_server():
    # Wait for database before importing app
    logger.info("Starting server initialization...")

    if not wait_for_database():
        logger.error("Failed to connect to database. Exiting.")
        return

    # Now import and start the app
    logger.info("Database is ready, importing application...")
    from app.main import app
    import uvicorn

    ssl_cert_path = os.getenv("SSL_CERT_PATH", "/app/ssl/cert.pem")
    ssl_key_path = os.getenv("SSL_KEY_PATH", "/app/ssl/key.pem")

    ssl_enabled = os.getenv("SSL_ENABLED", "false").lower() == "true"

    if ssl_enabled and os.path.exists(ssl_cert_path) and os.path.exists(ssl_key_path):
        print("🔐 Starting backend with HTTPS on port 8443")
        print(f"   Certificate: {ssl_cert_path}")
        print(f"   Private Key: {ssl_key_path}")

        # Use import string format for uvicorn
        uvicorn.run(
            "app.main:app",  # Import string format
            host="0.0.0.0",
            port=8443,
            ssl_certfile=ssl_cert_path,
            ssl_keyfile=ssl_key_path,
            reload=False
        )
    else:
        print("🌐 Starting backend with HTTP on port 8080 (HTTPS not enabled or certificates not found)")
        print(f"   SSL Enabled: {ssl_enabled}")
        print(f"   Cert exists: {os.path.exists(ssl_cert_path)}")
        print(f"   Key exists: {os.path.exists(ssl_key_path)}")
        
        # Use import string format for uvicorn
        uvicorn.run(
            "app.main:app",  # Import string format
            host="0.0.0.0",
            port=8080,
            reload=False
        )

if __name__ == "__main__":
    start_server()
