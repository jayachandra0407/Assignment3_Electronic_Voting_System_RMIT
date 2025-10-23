# voting-system/backend/app/config.py
import os

class Config:
    """Application configuration"""
    DEBUG = False  # Always False in production
    ENVIRONMENT = os.getenv("ENVIRONMENT", "production")
    
    # Security settings
    MAX_REQUEST_SIZE = 10 * 1024 * 1024  # 10MB
    
    # Logging
    # LOG_LEVEL = os.getenv("LOG_LEVEL", "ERROR")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "WARNING")

    LOG_FILE = "app_errors.log"

class DevelopmentConfig(Config):
    """Development-specific configuration"""
    DEBUG = True
    ENVIRONMENT = "development"
    LOG_LEVEL = "DEBUG"

class ProductionConfig(Config):
    """Production-specific configuration"""
    DEBUG = False
    ENVIRONMENT = "production"
    # LOG_LEVEL = "ERROR"

# Select config based on environment
if os.getenv("ENVIRONMENT") == "development":
    config = DevelopmentConfig()
else:
    config = ProductionConfig()

