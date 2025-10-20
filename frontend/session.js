/**
 * Session Management Helper
 * Handles authentication, authorization, and session protection
 */

// Session Storage Keys
const SESSION_KEYS = {
  EMAIL: 'user_email',
  ROLE: 'user_role',
  NAME: 'user_name'
};

// Get current session data
function getSession() {
  return {
    email: sessionStorage.getItem(SESSION_KEYS.EMAIL) || localStorage.getItem(SESSION_KEYS.EMAIL),
    role: sessionStorage.getItem(SESSION_KEYS.ROLE) || localStorage.getItem(SESSION_KEYS.ROLE),
    name: sessionStorage.getItem(SESSION_KEYS.NAME) || localStorage.getItem(SESSION_KEYS.NAME)
  };
}

// Set session data
function setSession(email, role, name) {
  // Primary storage: sessionStorage (cleared on tab close)
  sessionStorage.setItem(SESSION_KEYS.EMAIL, email);
  sessionStorage.setItem(SESSION_KEYS.ROLE, role);
  sessionStorage.setItem(SESSION_KEYS.NAME, name);
  
  // Fallback storage: localStorage (persists across sessions)
  localStorage.setItem(SESSION_KEYS.EMAIL, email);
  localStorage.setItem(SESSION_KEYS.ROLE, role);
  localStorage.setItem(SESSION_KEYS.NAME, name);
}

// Clear session (logout)
function clearSession() {
  sessionStorage.clear();
  localStorage.clear();
}

// Check if user is authenticated
function isAuthenticated() {
  const session = getSession();
  return !!(session.email && session.role);
}

// Require authentication for page access
function requireAuth(allowedRoles = []) {
  const session = getSession();
  
  // Must have both email AND role
  if (!session.email || !session.role) {
    clearSession(); // Clear any stale data
    alert("Please login first to access this page");
    window.location.href = "login.html";
    return false;
  }
  
  // Check role-based access
  if (allowedRoles.length > 0 && !allowedRoles.includes(session.role)) {
    alert(`Access denied. This page is for ${allowedRoles.join(' or ')} only.`);
    redirectToDashboard(session.role);
    return false;
  }
  
  return true;
}

// Redirect to appropriate dashboard based on role
function redirectToDashboard(role) {
  switch (role) {
    case 'admin':
      window.location.replace("admin-dashboard.html");
      break;
    case 'candidate':
      window.location.replace("candidate-dashboard.html");
      break;
    case 'voter':
      window.location.replace("voter-dashboard.html");
      break;
    default:
      window.location.replace("login.html");
  }
}

// Logout handler
function logout() {
  if (confirm("Are you sure you want to logout?")) {
    clearSession();
    window.location.replace("index.html");
  }
}

// Prevent back button after logout
function preventBackAfterLogout() {
  window.history.pushState(null, "", window.location.href);
  window.onpopstate = function() {
    window.history.pushState(null, "", window.location.href);
  };
}

// Export functions for use in other files
window.SessionManager = {
  getSession,
  setSession,
  clearSession,
  isAuthenticated,
  requireAuth,
  redirectToDashboard,
  logout,
  preventBackAfterLogout
};