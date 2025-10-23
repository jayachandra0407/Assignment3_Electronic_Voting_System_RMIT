// frontend/security.js - Standalone Security Protection
console.log('🔒 SECURITY: Starting security initialization...');

// Store original functions
const originalEval = window.eval;
const originalFunction = window.Function;
const originalSetTimeout = window.setTimeout;
const originalSetInterval = window.setInterval;

// Override eval - COMPLETELY BLOCK
window.eval = function(code) {
    console.error('❌ SECURITY BLOCKED: eval() called with:', 
                 typeof code === 'string' ? code.substring(0, 50) + '...' : code);
    throw new EvalError('eval() is disabled for security. XSS protection active.');
};

// Override Function constructor
window.Function = function(...args) {
    if (args.length > 0 && typeof args[0] === 'string') {
        console.error('❌ SECURITY BLOCKED: Function() with string code');
        throw new EvalError('Dynamic code execution disabled for security.');
    }
    return originalFunction.apply(this, args);
};

// Override setTimeout
window.setTimeout = function(handler, timeout, ...args) {
    if (typeof handler === 'string') {
        console.error('❌ SECURITY BLOCKED: string-based setTimeout');
        throw new EvalError('String-based setTimeout disabled for security.');
    }
    return originalSetTimeout.call(this, handler, timeout, ...args);
};

// Override setInterval
window.setInterval = function(handler, timeout, ...args) {
    if (typeof handler === 'string') {
        console.error('❌ SECURITY BLOCKED: string-based setInterval');
        throw new EvalError('String-based setInterval disabled for security.');
    }
    return originalSetInterval.call(this, handler, timeout, ...args);
};

// Add safeDOM utilities
window.safeDOM = {
    setText: function(element, text) {
        if (element && text !== undefined) element.textContent = text;
    },
    createElement: function(tag, options = {}) {
        const element = document.createElement(tag);
        if (options.text) element.textContent = options.text;
        if (options.className) element.className = options.className;
        // Safely set attributes (block event handlers)
        if (options.attributes) {
            Object.entries(options.attributes).forEach(([key, value]) => {
                if (!key.startsWith('on')) {
                    element.setAttribute(key, value);
                }
            });
        }
        return element;
    },
    sanitizeHTML: function(html) {
        const div = document.createElement('div');
        div.textContent = html;
        return div.innerHTML;
    }
};

console.log('✅ SECURITY: Protection activated!');
console.log('   - eval() blocked');
console.log('   - Function() with strings blocked'); 
console.log('   - String timers blocked');
console.log('   - safeDOM utilities available');