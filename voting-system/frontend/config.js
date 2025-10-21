// /frontend/config.js - Use HTTP as per setup guide
(function () {
  const getApiBaseUrl = function() {
    // Use HTTP port 8080 as per the setup guide
    return "http://localhost:8080";
  };

  window.API_BASE = getApiBaseUrl();
  console.log('🔧 Config: Using API base URL:', window.API_BASE);
})();