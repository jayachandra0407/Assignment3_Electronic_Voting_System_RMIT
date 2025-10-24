// frontend/dom-security.js - Safe DOM Manipulation
class DOMSecurity {
    // Safe method to set content - ALWAYS use instead of innerHTML
    static setSafeContent(element, content) {
        if (!element) {
            console.error('❌ DOMSecurity: No element provided');
            return;
        }
        
        if (content === undefined || content === null) {
            element.textContent = '';
            return;
        }
        
        // ALWAYS use textContent - never innerHTML
        element.textContent = content;
        console.log('✅ DOMSecurity: Used safe textContent instead of dangerous innerHTML');
    }
    
    // Safe element creation
    static createSafeElement(tag, options = {}) {
        const element = document.createElement(tag);
        
        // Safe content setting
        if (options.text !== undefined) {
            element.textContent = options.text;
        }
        
        // Safe classes
        if (options.className) {
            element.className = options.className;
        }
        
        // Safe ID
        if (options.id) {
            element.id = options.id;
        }
        
        // Safe attributes (block event handlers)
        if (options.attributes) {
            Object.entries(options.attributes).forEach(([key, value]) => {
                if (key.startsWith('on')) {
                    console.warn('⚠️ DOMSecurity: Blocked dangerous event handler:', key);
                    return;
                }
                element.setAttribute(key, value);
            });
        }
        
        return element;
    }
    
    // For when you MUST render HTML (use with extreme caution)
    static safeHTMLRender(container, content) {
        if (!container) return;
        
        if (typeof content === 'string') {
            // Basic HTML sanitization
            const sanitized = content
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#x27;')
                .replace(/&/g, '&amp;');
            container.innerHTML = sanitized;
            console.warn('⚠️ DOMSecurity: Used safeHTMLRender - ensure this is necessary');
        } else {
            container.textContent = content;
        }
    }
    
    // Security audit - find dangerous patterns in your code
    static auditPage() {
        console.log('🔍 DOMSecurity: Scanning for dangerous patterns...');
        
        let issuesFound = 0;
        
        // Check script tags for innerHTML usage
        const scripts = document.querySelectorAll('script');
        scripts.forEach((script, index) => {
            const scriptContent = script.textContent || script.innerHTML;
            if (scriptContent.includes('innerHTML')) {
                console.warn(`⚠️ Issue ${++issuesFound}: Found innerHTML in script ${index + 1}`);
                console.warn('   Replace with: DOMSecurity.setSafeContent(element, text)');
            }
        });
        
        // Check for inline event handlers
        const elementsWithHandlers = document.querySelectorAll('*');
        elementsWithHandlers.forEach(element => {
            const attributes = Array.from(element.attributes);
            attributes.forEach(attr => {
                if (attr.name.startsWith('on') && attr.name !== 'onload') {
                    console.warn(`⚠️ Issue ${++issuesFound}: Found inline event handler: ${attr.name}`);
                    console.warn('   Move to safe event listeners in JavaScript');
                }
            });
        });
        
        if (issuesFound === 0) {
            console.log('✅ DOMSecurity: No dangerous patterns found!');
        } else {
            console.log(`🔍 DOMSecurity: Found ${issuesFound} potential security issues`);
        }
        
        return issuesFound;
    }
}

// Make it globally available
window.DOMSecurity = DOMSecurity;
console.log('✅ DOM Security utilities loaded');