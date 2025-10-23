// Frontend Server - UPDATED FOR DUAL HTTP/HTTPS
console.log('🚀 Starting Voting System Frontend Server');
console.log('📅 Last updated:', new Date().toISOString());

const express = require('express');
const https = require('https');
const http = require('http');
const fs = require('fs');
const path = require('path');

const app = express();
const HTTP_PORT = process.env.HTTP_PORT || 3000;
const HTTPS_PORT = process.env.HTTPS_PORT || 3443;

// Serve static files
app.use(express.static(__dirname));

// SPA fallback for all other routes
app.use((req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

// SSL configuration
const httpsEnabled = process.env.HTTPS_ENABLED === 'true';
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
          resolve();
        } else {
          reject(err);
        }
      });
  });
}

// Start servers with error handling
async function startServers() {
  try {
    // Always start HTTP server (port 3000) - NO SSL WARNINGS
    console.log('🌐 Starting HTTP server (no SSL warnings)...');
    await startServer(http.createServer(app), HTTP_PORT, '🌐 HTTP');
    
    // Start HTTPS server if enabled (port 3443)
    if (httpsEnabled && fs.existsSync(certPath) && fs.existsSync(keyPath)) {
      console.log('🔐 Starting HTTPS server...');
      const options = {
        cert: fs.readFileSync(certPath),
        key: fs.readFileSync(keyPath)
      };
      await startServer(https.createServer(options, app), HTTPS_PORT, '🔐 HTTPS');
      console.log('✅ Frontend configured for DUAL MODE: HTTP + HTTPS');
      console.log('⚠️  HTTPS may show browser warnings for self-signed certificate');
      console.log('   Click "Advanced" → "Proceed to localhost" to continue');
    } else {
      console.log('ℹ️  HTTPS not available (certificates not found)');
    }
    
    console.log('');
    console.log('🎉 Frontend ready!');
    console.log('   📡 HTTP:  http://localhost:3000  (recommended - no warnings)');
    if (httpsEnabled) {
      console.log('   🔐 HTTPS: https://localhost:3443 (secure)');
    }
    console.log('');
  } catch (err) {
    console.error('Failed to start server:', err);
    process.exit(1);
  }
}

startServers();