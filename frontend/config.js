// /frontend/config.js - Simple API Configuration
(function () {
    // Always use HTTP for development (port 8000)
    window.API_BASE = "http://localhost:8000";
    
    console.log('🔧 Config: Using API base URL:', window.API_BASE);
    console.log('🌐 HTTP Mode - Standard communication (no SSL warnings)');
})();