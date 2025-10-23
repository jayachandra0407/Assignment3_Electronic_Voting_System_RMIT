#!/usr/bin/env python3
"""
SSL Server for FastAPI - Supports BOTH HTTP and HTTPS simultaneously
"""
import os
import time
import logging
import multiprocessing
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

def start_http_server():
    """Start HTTP server on port 8000"""
    import uvicorn
    logger.info("🌐 Starting HTTP server on port 8000...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        log_level="info",
        access_log=True
    )

def start_https_server():
    """Start HTTPS server on port 8443"""
    import uvicorn
    ssl_cert_path = os.getenv("SSL_CERT_PATH", "/app/ssl/cert.pem")
    ssl_key_path = os.getenv("SSL_KEY_PATH", "/app/ssl/key.pem")
    
    if os.path.exists(ssl_cert_path) and os.path.exists(ssl_key_path):
        logger.info("🔐 Starting HTTPS server on port 8443...")
        logger.info(f"   Certificate: {ssl_cert_path}")
        logger.info(f"   Private Key: {ssl_key_path}")
        
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8443,
            ssl_certfile=ssl_cert_path,
            ssl_keyfile=ssl_key_path,
            log_level="info",
            access_log=True
        )
    else:
        logger.error("❌ SSL certificates not found!")
        logger.error(f"   Looking for cert: {ssl_cert_path}")
        logger.error(f"   Looking for key: {ssl_key_path}")

def start_server():
    """Start both HTTP and HTTPS servers"""
    # Wait for database before importing app
    logger.info("Starting server initialization...")

    if not wait_for_database():
        logger.error("Failed to connect to database. Exiting.")
        return

    logger.info("Database is ready, starting servers...")
    
    https_enabled = os.getenv("HTTPS_ENABLED", "true").lower() == "true"
    
    if https_enabled:
        # Start both HTTP and HTTPS using multiprocessing
        logger.info("🚀 Starting DUAL MODE: HTTP + HTTPS")
        logger.info("   📡 HTTP:  http://localhost:8000  (no warnings)")
        logger.info("   🔐 HTTPS: https://localhost:8443 (secure)")
        
        # Start HTTP server in separate process
        http_process = multiprocessing.Process(target=start_http_server)
        http_process.start()
        
        # Start HTTPS server in main process
        start_https_server()
        
        # If HTTPS exits, clean up HTTP process
        http_process.terminate()
        http_process.join()
    else:
        # HTTP only mode
        logger.info("🌐 Starting HTTP-only mode on port 8000")
        start_http_server()

if __name__ == "__main__":
    start_server()