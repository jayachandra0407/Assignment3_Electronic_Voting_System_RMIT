# backend/app/security/credential_manager.py
import secrets
import string
import hashlib
import logging
from typing import Tuple, Optional
from datetime import datetime

class CredentialManager:
    def __init__(self, min_length: int = 12, min_entropy: float = 3.5):
        self.min_length = min_length
        self.min_entropy = min_entropy
        self.default_credentials_blacklist = self._load_default_credentials_blacklist()
    
    def _load_default_credentials_blacklist(self) -> set:
        """Load known default username/password combinations"""
        return {
            ('admin', 'admin'), ('admin', 'password'), ('admin', '123456'),
            ('root', 'root'), ('root', 'toor'), ('administrator', 'password'),
            ('user', 'user'), ('guest', 'guest'), ('test', 'test'),
            ('admin', 'Admin123'), ('admin', 'Admin123!'), ('admin', 'Password1!')
        }
    
    def generate_secure_password(self) -> str:
        """Generate system-generated complex password"""
        while True:
            # Ensure minimum length and character diversity
            upper = secrets.choice(string.ascii_uppercase)
            lower = secrets.choice(string.ascii_lowercase)
            digits = secrets.choice(string.digits)
            special = secrets.choice('!@#$%^&*()_+-=[]{}|;:,.<>?')
            
            # Remaining characters
            remaining_length = self.min_length - 4
            all_chars = string.ascii_letters + string.digits + '!@#$%^&*()_+-=[]{}|;:,.<>?'
            remaining = ''.join(secrets.choice(all_chars) for _ in range(remaining_length))
            
            # Combine all parts and shuffle manually (secrets doesn't have sample)
            password_chars = list(upper + lower + digits + special + remaining)
            
            # Manual Fisher-Yates shuffle for security
            for i in range(len(password_chars) - 1, 0, -1):
                j = secrets.randbelow(i + 1)
                password_chars[i], password_chars[j] = password_chars[j], password_chars[i]
            
            password = ''.join(password_chars)
            
            if self._calculate_entropy(password) >= self.min_entropy:
                return password
    
    def _calculate_entropy(self, password: str) -> float:
        """Calculate password entropy"""
        char_set_size = 0
        if any(c in string.ascii_lowercase for c in password):
            char_set_size += 26
        if any(c in string.ascii_uppercase for c in password):
            char_set_size += 26
        if any(c in string.digits for c in password):
            char_set_size += 10
        if any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password):
            char_set_size += 25
        
        entropy = len(password) * (char_set_size ** 0.5)
        return entropy
    
    def is_default_credential(self, username: str, password: str) -> bool:
        """Check if credentials match known defaults"""
        return (username.lower(), password.lower()) in self.default_credentials_blacklist
    
    def validate_password_strength(self, password: str) -> Tuple[bool, str]:
        """Validate password meets strength requirements"""
        if len(password) < self.min_length:
            return False, f"Password must be at least {self.min_length} characters"
        
        if not any(c in string.ascii_lowercase for c in password):
            return False, "Password must contain lowercase letters"
        
        if not any(c in string.ascii_uppercase for c in password):
            return False, "Password must contain uppercase letters"
        
        if not any(c in string.digits for c in password):
            return False, "Password must contain digits"
        
        if not any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password):
            return False, "Password must contain special characters"
        
        if self._calculate_entropy(password) < self.min_entropy:
            return False, "Password entropy too low"
        
        return True, "Password meets strength requirements"