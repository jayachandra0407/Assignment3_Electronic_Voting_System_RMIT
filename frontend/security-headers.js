// frontend/security-headers.js - Client-Side XSS Protection
(function() {
    'use strict';
    
    console.log('🛡️ Initializing client-side security protection...');
    
    // 1. CSP IS NOW HANDLED BY BACKEND - Commenting out frontend CSP to avoid conflicts
    /*
    if (!document.querySelector('meta[http-equiv="Content-Security-Policy"]')) {
        const meta = document.createElement('meta');
        meta.httpEquiv = 'Content-Security-Policy';
        meta.content = "default-src 'self'; " +
                      "script-src 'self' 'unsafe-inline'; " +
                      "style-src 'self' 'unsafe-inline'; " +
                      "font-src 'self'; " +
                      "connect-src 'self' http://localhost:8000 https://localhost:8443; " +
                      "img-src 'self' data: https:; " +
                      "frame-ancestors 'none'; " +
                      "base-uri 'self'; " +
                      "form-action 'self'; " +
                      "object-src 'none';";
        document.head.appendChild(meta);
        console.log('✅ CSP meta tag injected');
    }
    */
    
    // 2. Override dangerous JavaScript functions
    const originalEval = window.eval;
    window.eval = function(code) {
        console.error('❌ SECURITY BLOCKED: eval() called with:', 
                     typeof code === 'string' ? code.substring(0, 100) : code);
        throw new EvalError('eval() is disabled for security reasons. This prevents XSS attacks.');
    };
    
    const originalFunction = window.Function;
    window.Function = function(...args) {
        const codeString = args[0];
        if (typeof codeString === 'string') {
            console.error('❌ SECURITY BLOCKED: Function() called with string code');
            throw new EvalError('Function() with string code is disabled for security reasons.');
        }
        return originalFunction.apply(this, args);
    };
    
    // 3. Block string-based timers (common XSS vector)
    const originalSetTimeout = window.setTimeout;
    window.setTimeout = function(handler, timeout, ...args) {
        if (typeof handler === 'string') {
            console.error('❌ SECURITY BLOCKED: string-based setTimeout');
            throw new EvalError('String-based setTimeout is disabled for security.');
        }
        return originalSetTimeout.call(this, handler, timeout, ...args);
    };
    
    const originalSetInterval = window.setInterval;
    window.setInterval = function(handler, timeout, ...args) {
        if (typeof handler === 'string') {
            console.error('❌ SECURITY BLOCKED: string-based setInterval');
            throw new EvalError('String-based setInterval is disabled for security.');
        }
        return originalSetInterval.call(this, handler, timeout, ...args);
    };
    
    // 4. Safe DOM manipulation utilities
    window.safeDOM = {
        setText: function(element, text) {
            if (element && text !== undefined) {
                element.textContent = text; // Safe - no HTML parsing
            }
        },
        
        createElement: function(tag, options = {}) {
            const element = document.createElement(tag);
            if (options.text) element.textContent = options.text;
            if (options.className) element.className = options.className;
            if (options.id) element.id = options.id;
            
            // Safely set attributes (block event handlers)
            if (options.attributes) {
                Object.entries(options.attributes).forEach(([key, value]) => {
                    if (!key.startsWith('on')) { // Block onclick, onload, etc.
                        element.setAttribute(key, value);
                    } else {
                        console.warn('⚠️ Blocked dangerous attribute:', key);
                    }
                });
            }
            return element;
        },
        
        // Safe HTML sanitization (basic)
        sanitizeHTML: function(html) {
            if (typeof html !== 'string') return html;
            const div = document.createElement('div');
            div.textContent = html; // This escapes HTML
            return div.innerHTML;
        }
    };
    
    // 5. Test that security is working
    setTimeout(() => {
        console.log('🛡️ Security protection active:');
        console.log('   - eval() blocked ✅');
        console.log('   - Function() blocked ✅');
        console.log('   - String timers blocked ✅');
        console.log('   - Safe DOM utilities available ✅');
        
        // Verify protection is working
        try {
            eval('test');
            console.log('❌ SECURITY FAILED: eval() still works');
        } catch (e) {
            console.log('✅ SECURITY WORKING: eval() properly blocked');
        }
    }, 100);
    
})();