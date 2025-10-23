// /frontend/config.js - Dual HTTP/HTTPS Configuration
(function () {
  const getApiBaseUrl = function() {
    // Check if current page is using HTTPS
    const isHttps = window.location.protocol === 'https:';
    
    if (isHttps) {
      // Use HTTPS backend (port 8443)
      return "https://localhost:8443";
    } else {
      // Use HTTP backend (port 8000) - NO SSL WARNINGS!
      return "http://localhost:8000";
    }
  };

  window.API_BASE = getApiBaseUrl();
  console.log('🔧 Config: Using API base URL:', window.API_BASE);
  
  if (window.location.protocol === 'https:') {
    console.log('🔐 HTTPS Mode - Secure communication');
  } else {
    console.log('🌐 HTTP Mode - Standard communication (no SSL warnings)');
  }
})();