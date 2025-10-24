class TokenSecurity {
    static #token = null;
    static #tokenExpiry = null;
    
    // Set token with optional expiry
    static setToken(token, expiryMinutes = 30) {
        try {
            if (!token) return false;
            this.#token = token;
            this.#tokenExpiry = new Date(Date.now() + expiryMinutes * 60000);
            return true;
        } catch {
            return false;
        }
    }

    // Get token if valid
    static getToken() {
        if (!this.isValidToken()) {
            this.clearTokens();
            return null;
        }
        return this.#token;
    }

    // Validate token and expiry
    static isValidToken(token = this.#token) {
        if (!token || !this.#tokenExpiry) return false;
        if (new Date() > this.#tokenExpiry) {
            this.clearTokens();
            return false;
        }
        return true;
    }

    // Check if user is authenticated
    static isAuthenticated() {
        return this.isValidToken();
    }

    // Clear tokens and session
    static clearTokens() {
        this.#token = null;
        this.#tokenExpiry = null;
    }
}

// Make TokenSecurity available globally
window.TokenSecurity = TokenSecurity;