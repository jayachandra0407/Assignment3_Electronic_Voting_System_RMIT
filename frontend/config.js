// config.js - Use localhost for host browser access
(function () {
  const getApiBaseUrl = function() {
    if (window.location.protocol === 'https:') {
      return "https://localhost:8443"; // ← Back to localhost
    } else {
      return "http://localhost:8443";  // ← Back to localhost
    }
  };

  window.API_BASE = getApiBaseUrl();
  console.log('🔧 Config: Using API base URL:', window.API_BASE);
})();