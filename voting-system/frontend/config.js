// // /frontend/config.js
// (function () {
//   const DEFAULT = "http://localhost:8080"; // backend URL for docker-compose setup
//   window.API_BASE = "http://localhost:8080";
// })();

// /frontend/config.js - Updated for HTTPS support
(function () {
  // Determine API base URL based on current protocol
  const getApiBaseUrl = function() {
    if (window.location.protocol === 'https:') {
      return "https://localhost:8443"; // HTTPS backend
    } else {
      return "http://localhost:8080";  // HTTP backend (fallback)
    }
  };

  // Auto-redirect to HTTPS in production (optional - commented out for now)
  const forceHttps = function() {
    if (window.location.protocol === 'http:' && 
        window.location.hostname !== 'localhost' &&
        window.location.hostname !== '127.0.0.1') {
      window.location.href = window.location.href.replace('http:', 'https:');
    }
  };

  // Apply configuration
  window.API_BASE = getApiBaseUrl();
  window.forceHttps = forceHttps;
  
  console.log('🔧 Config: Using API base URL:', window.API_BASE);
  console.log('🔧 Config: Current protocol:', window.location.protocol);
  
  // Uncomment the line below to auto-redirect to HTTPS in production
  // forceHttps();
})();