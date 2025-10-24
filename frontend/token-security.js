// frontend/token-security.js - Session Token Protection
class TokenSecurity {
    // Store token securely in sessionStorage (cleared when browser closes)
    static setToken(token) {
        if (!token || typeof token !== 'string') {
            console.error('❌ TokenSecurity: Invalid token provided');
            return false;
        }
        
        // Basic token validation
        if (token.length < 10) {
            console.error('❌ TokenSecurity: Token too short');
            return false;
        }
        
        // Store in sessionStorage (more secure than localStorage)
        sessionStorage.setItem('auth_token', token);
        console.log('✅ TokenSecurity: Token stored securely in sessionStorage');
        return true;
    }
    
    // Retrieve token safely
    static getToken() {
        const token = sessionStorage.getItem('auth_token');
        if (!token) {
            console.log('🔐 TokenSecurity: No token found');
            return null;
        }
        
        // Validate token format
        if (!this.isValidToken(token)) {
            console.error('❌ TokenSecurity: Invalid token format');
            this.clearTokens();
            return null;
        }
        
        return token;
    }
    
    // Clear all tokens (logout)
    static clearTokens() {
        sessionStorage.removeItem('auth_token');
        localStorage.removeItem('auth_token'); // Clean up any legacy tokens
        console.log('✅ TokenSecurity: All tokens cleared');
    }
    
    // Validate token format
    static isValidToken(token) {
        if (!token || typeof token !== 'string') return false;
        if (token.length < 10) return false; // Basic length check
        
        // Basic JWT format check (3 parts separated by dots)
        if (token.split('.').length === 3) {
            return true;
        }
        
        // Allow other token formats but with basic validation
        return token.length >= 10 && token.length <= 2000;
    }
    
    // Check if user is authenticated
    static isAuthenticated() {
        return this.getToken() !== null;
    }
    
    // Add token to fetch requests automatically
    static async secureFetch(url, options = {}) {
        const token = this.getToken();
        
        const config = {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        };
        
        // Add authorization header if token exists
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        
        try {
            const response = await fetch(url, config);
            
            // Auto-logout on 401 Unauthorized
            if (response.status === 401) {
                console.warn('🔐 TokenSecurity: Token expired, clearing...');
                this.clearTokens();
                window.location.href = '/login.html'; // Redirect to login
            }
            
            return response;
        } catch (error) {
            console.error('❌ TokenSecurity: Fetch failed:', error);
            throw error;
        }
    }
}

// Make it globally available
window.TokenSecurity = TokenSecurity;
console.log('✅ Token Security utilities loaded');