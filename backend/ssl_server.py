import sys
import os
import time
import pymysql
import logging
import uvicorn

# Add the backend/app directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
app_dir = os.path.join(current_dir, 'app')
sys.path.insert(0, app_dir)

print(f"🔧 Python path: {sys.path}")

def wait_for_database(max_attempts=10, delay=3):
    """Wait for database to be ready"""
    db_host = os.getenv("DB_HOST", "db")
    db_port = int(os.getenv("DB_PORT", "3306"))
    db_user = os.getenv("DB_USER", "votinguser")
    db_password = os.getenv("DB_PASSWORD", "votingpass")
    db_name = os.getenv("DB_NAME", "votingdb")
    
    for attempt in range(max_attempts):
        try:
            conn = pymysql.connect(
                host=db_host,
                port=db_port,
                user=db_user,
                password=db_password,
                database=db_name,
                connect_timeout=5
            )
            conn.close()
            print("✅ Database connection successful!")
            return True
        except Exception as e:
            print(f"⚠️ Database connection attempt {attempt + 1}/{max_attempts} failed: {e}")
            if attempt < max_attempts - 1:
                print(f"⏳ Waiting {delay} seconds before retry...")
                time.sleep(delay)
    
    raise Exception(f"Failed to connect to database after {max_attempts} attempts")

def start_server():
    """Start the SSL server after database is ready"""
    try:
        # Wait for database to be ready
        wait_for_database()
        
        print("✅ Database is ready, starting SSL server...")
        
        # Import and start the FastAPI app with SSL
        from main import app
        
        ssl_keyfile = os.getenv("SSL_KEYFILE", "/app/ssl/key.pem")
        ssl_certfile = os.getenv("SSL_CERTFILE", "/app/ssl/cert.pem")
        
        print(f"🔐 SSL Key: {ssl_keyfile}")
        print(f"🔐 SSL Cert: {ssl_certfile}")
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8443,
            ssl_keyfile=ssl_keyfile,
            ssl_certfile=ssl_certfile,
            log_level="info"
        )
        
    except Exception as e:
        logging.error(f"Failed to start server: {e}")
        raise

if __name__ == "__main__":
    start_server()