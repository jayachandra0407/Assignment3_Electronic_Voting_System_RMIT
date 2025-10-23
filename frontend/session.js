/**
 * Session Management Helper with Auto-Logout
 * Handles authentication, authorization, and 10-minute inactivity timeout
 */

// Session Storage Keys
const SESSION_KEYS = {
  EMAIL: 'user_email',
  ROLE: 'user_role',
  NAME: 'user_name',
  LAST_ACTIVITY: 'last_activity'
};

// ============ AUTO-LOGOUT CONFIGURATION ============
const INACTIVITY_TIMEOUT_MS = 10 * 60 * 1000; // 10 minutes
const CHECK_INTERVAL_MS = 30 * 1000; // Check every 30 seconds
const WARNING_TIME_MS = 2 * 60 * 1000; // Warn 2 minutes before logout

let inactivityTimer = null;
let warningTimer = null;
let checkInterval = null;

// Get current session data
function getSession() {
  return {
    email: sessionStorage.getItem(SESSION_KEYS.EMAIL) || localStorage.getItem(SESSION_KEYS.EMAIL),
    role: sessionStorage.getItem(SESSION_KEYS.ROLE) || localStorage.getItem(SESSION_KEYS.ROLE),
    name: sessionStorage.getItem(SESSION_KEYS.NAME) || localStorage.getItem(SESSION_KEYS.NAME),
    lastActivity: sessionStorage.getItem(SESSION_KEYS.LAST_ACTIVITY) || localStorage.getItem(SESSION_KEYS.LAST_ACTIVITY)
  };
}

// Set session data
function setSession(email, role, name) {
  const now = Date.now().toString();
  
  // Primary storage: sessionStorage (cleared on tab close)
  sessionStorage.setItem(SESSION_KEYS.EMAIL, email);
  sessionStorage.setItem(SESSION_KEYS.ROLE, role);
  sessionStorage.setItem(SESSION_KEYS.NAME, name);
  sessionStorage.setItem(SESSION_KEYS.LAST_ACTIVITY, now);
  
  // Fallback storage: localStorage (persists across sessions)
  localStorage.setItem(SESSION_KEYS.EMAIL, email);
  localStorage.setItem(SESSION_KEYS.ROLE, role);
  localStorage.setItem(SESSION_KEYS.NAME, name);
  localStorage.setItem(SESSION_KEYS.LAST_ACTIVITY, now);
  
  // Start inactivity monitoring
  startInactivityMonitoring();
}

// Update last activity timestamp
function updateActivity() {
  const now = Date.now().toString();
  sessionStorage.setItem(SESSION_KEYS.LAST_ACTIVITY, now);
  localStorage.setItem(SESSION_KEYS.LAST_ACTIVITY, now);
  
  // Reset warning if it was shown
  if (warningTimer) {
    clearTimeout(warningTimer);
    warningTimer = null;
    hideInactivityWarning();
  }
  
  // Reset logout timer
  if (inactivityTimer) {
    clearTimeout(inactivityTimer);
  }
  
  // Set new logout timer
  inactivityTimer = setTimeout(() => {
    handleInactivityLogout();
  }, INACTIVITY_TIMEOUT_MS);
  
  // Set warning timer (2 minutes before logout)
  warningTimer = setTimeout(() => {
    showInactivityWarning();
  }, INACTIVITY_TIMEOUT_MS - WARNING_TIME_MS);
}

// Show inactivity warning modal
function showInactivityWarning() {
  // Remove existing warning if any
  hideInactivityWarning();
  
  const warningDiv = document.createElement('div');
  warningDiv.id = 'inactivity-warning';
  warningDiv.style.cssText = `
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.8);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 10000;
  `;
  
  warningDiv.innerHTML = `
    <div style="background: white; padding: 30px; border-radius: 12px; max-width: 400px; text-align: center; box-shadow: 0 20px 60px rgba(0,0,0,0.3);">
      <div style="font-size: 48px; margin-bottom: 15px;">⏰</div>
      <h3 style="color: #dc2626; margin: 0 0 15px 0;">Session Expiring Soon</h3>
      <p style="color: #6b7280; margin-bottom: 20px;">
        You will be logged out in <strong id="countdown">2:00</strong> due to inactivity.
      </p>
      <button id="stay-logged-in" style="
        width: 100%;
        padding: 12px;
        background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-size: 16px;
        font-weight: bold;
        cursor: pointer;
      ">
        Stay Logged In
      </button>
    </div>
  `;
  
  document.body.appendChild(warningDiv);
  
  // Start countdown
  let secondsLeft = 120; // 2 minutes
  const countdownInterval = setInterval(() => {
    secondsLeft--;
    const minutes = Math.floor(secondsLeft / 60);
    const seconds = secondsLeft % 60;
    const countdownEl = document.getElementById('countdown');
    if (countdownEl) {
      countdownEl.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
    }
    
    if (secondsLeft <= 0) {
      clearInterval(countdownInterval);
    }
  }, 1000);
  
  // Handle stay logged in button
  document.getElementById('stay-logged-in').onclick = () => {
    clearInterval(countdownInterval);
    hideInactivityWarning();
    updateActivity(); // Reset activity
  };
}

// Hide inactivity warning
function hideInactivityWarning() {
  const warning = document.getElementById('inactivity-warning');
  if (warning) {
    warning.remove();
  }
}

// Handle automatic logout due to inactivity
function handleInactivityLogout() {
  hideInactivityWarning();
  
  // Show logout message
  const logoutDiv = document.createElement('div');
  logoutDiv.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: #dc2626;
    color: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    z-index: 10001;
  `;
  logoutDiv.innerHTML = '<strong>⏰ Session expired due to inactivity</strong>';
  document.body.appendChild(logoutDiv);
  
  // Logout
  setTimeout(() => {
    clearSession();
    window.location.replace('index.html');
  }, 2000);
}

// Start monitoring user activity
function startInactivityMonitoring() {
  // Stop existing monitoring if any
  stopInactivityMonitoring();
  
  // Update activity on user interactions
  const activityEvents = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart', 'click'];
  activityEvents.forEach(event => {
    document.addEventListener(event, updateActivity, { passive: true });
  });
  
  // Initialize activity timestamp
  updateActivity();
  
  // Check for inactivity periodically
  checkInterval = setInterval(() => {
    const session = getSession();
    if (!session.email || !session.lastActivity) {
      return;
    }
    
    const lastActivity = parseInt(session.lastActivity);
    const now = Date.now();
    const timeSinceActivity = now - lastActivity;
    
    // If inactive for more than timeout, logout
    if (timeSinceActivity > INACTIVITY_TIMEOUT_MS) {
      handleInactivityLogout();
    }
  }, CHECK_INTERVAL_MS);
}

// Stop monitoring user activity
function stopInactivityMonitoring() {
  if (inactivityTimer) {
    clearTimeout(inactivityTimer);
    inactivityTimer = null;
  }
  
  if (warningTimer) {
    clearTimeout(warningTimer);
    warningTimer = null;
  }
  
  if (checkInterval) {
    clearInterval(checkInterval);
    checkInterval = null;
  }
  
  hideInactivityWarning();
}

// Clear session (logout)
function clearSession() {
  stopInactivityMonitoring();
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
    clearSession();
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
  
  // Start monitoring if not already started
  if (!checkInterval) {
    startInactivityMonitoring();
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
  preventBackAfterLogout,
  updateActivity // Expose for manual activity updates if needed
};

// Auto-start monitoring if user is already logged in
if (isAuthenticated()) {
  startInactivityMonitoring();
}

// Display session info in console (for debugging)
console.log('🔐 Session Manager Initialized');
console.log('⏰ Auto-logout after 10 minutes of inactivity');
console.log('⚠️ Warning shown 2 minutes before logout');