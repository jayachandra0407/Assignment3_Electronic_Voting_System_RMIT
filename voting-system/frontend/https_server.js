// Add these lines at the VERY TOP of frontend/https_server.js
console.log('🚀 DEBUG: Using ports 3000 (HTTP) and 3001 (HTTPS)');
console.log('🚀 DEBUG: File last updated:', new Date().toISOString());

const express = require('express');
const https = require('https');
const http = require('http');
const fs = require('fs');
const path = require('path');

const app = express();
const HTTP_PORT = process.env.HTTP_PORT || 3000;  // HTTP on 3000
const HTTPS_PORT = process.env.HTTPS_PORT || 3001; // HTTPS on 3001

// Serve static files
app.use(express.static(__dirname));

// SPA fallback for all other routes
app.use((req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

// SSL configuration
const sslEnabled = process.env.HTTPS_ENABLED === 'true';
const certPath = '/app/ssl/cert.pem';
const keyPath = '/app/ssl/key.pem';

// Error handling function
function startServer(server, port, type) {
  return new Promise((resolve, reject) => {
    server.listen(port, '0.0.0.0')
      .on('listening', () => {
        console.log(`✅ ${type} server running on port ${port}`);
        console.log(`   Access via: ${type.toLowerCase()}://localhost:${port}`);
        resolve();
      })
      .on('error', (err) => {
        if (err.code === 'EADDRINUSE') {
          console.log(`⚠️  Port ${port} is busy for ${type}. Skipping...`);
          resolve(); // Don't reject, just skip this server
        } else {
          reject(err);
        }
      });
  });
}

// Start servers with error handling
async function startServers() {
  try {
    // Always start HTTP server
    await startServer(http.createServer(app), HTTP_PORT, '🌐 HTTP');
    
    // Start HTTPS server if enabled and certificates exist
    if (sslEnabled && fs.existsSync(certPath) && fs.existsSync(keyPath)) {
      const options = {
        cert: fs.readFileSync(certPath),
        key: fs.readFileSync(keyPath)
      };
      await startServer(https.createServer(options, app), HTTPS_PORT, '🔒 HTTPS');
      console.log('✅ Frontend configured for both HTTP and HTTPS');
    } else if (sslEnabled) {
      console.log('⚠️  HTTPS enabled but certificates not found');
    } else {
      console.log('ℹ️  HTTPS disabled - HTTP only');
    }
    
    console.log('Frontend server started successfully');
  } catch (err) {
    console.error('Failed to start server:', err);
    process.exit(1);
  }
}

startServers();