from fastapi import Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import re

class SecurityHeaders:
    """Security headers middleware for FastAPI"""
    
    @staticmethod
    def setup_security(app):
        print("🛡️  SECURITY: Setting up FastAPI security middleware...")
        
        # Add CORS middleware
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["http://localhost:3000", "https://localhost:3000"],
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE"],
            allow_headers=["*"],
        )
        
        # Add trusted hosts middleware
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["localhost", "127.0.0.1", "0.0.0.0"]
        )
        
        # Add security headers middleware
        @app.middleware("http")
        async def add_security_headers(request: Request, call_next):
            response = await call_next(request)
            
            # csp_policy = (
            #     "default-src 'self'; "
            #     "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "  # Allow Swagger scripts
            #     "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "  # Allow Swagger styles
            #     "font-src 'self' https://fonts.gstatic.com; "  # Allow Swagger fonts
            #     "connect-src 'self'; "
            #     "img-src 'self' data: https:; "  # Allow external images
            #     "frame-ancestors 'none'; "
            #     "base-uri 'self'; "
            #     "form-action 'self'; "
            #     "object-src 'none'; "
            #     "media-src 'self'"
            # )
                                  
            # Add security headers
            # response.headers["Content-Security-Policy"] = csp_policy
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-XSS-Protection"] = "1; mode=block"
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            
            print(f"🛡️  SECURITY: Headers applied to {request.url}")  # DEBUG
            return response

    @staticmethod
    def sanitize_input(data):
        """Sanitize user input to prevent XSS attacks"""
        if isinstance(data, str):
            # Remove script tags and event handlers
            sanitized = re.sub(r'<script.*?>.*?</script>', '', data, flags=re.IGNORECASE | re.DOTALL)
            sanitized = re.sub(r'javascript:', '', sanitized, flags=re.IGNORECASE)
            sanitized = re.sub(r'on\w+=', '', sanitized, flags=re.IGNORECASE)  # onload, onerror, etc.
            sanitized = re.sub(r'[<>"\'()]', '', sanitized)  # Remove dangerous characters
            return sanitized.strip()
        elif isinstance(data, dict):
            return {k: SecurityHeaders.sanitize_input(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [SecurityHeaders.sanitize_input(item) for item in data]
        return data