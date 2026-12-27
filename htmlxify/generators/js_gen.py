"""
JS Generator - Secure JavaScript with XSS prevention
"""

import json
from typing import Dict, Any, List, Set


class JSGenerator:
    """
    Generates JavaScript for:
    - API call handlers
    - Dynamic data binding
    - Animation cleanup
    """
    
    def __init__(self, ast: Dict[str, Any]):
        self.ast = ast
        self.scripts: List[str] = []
        self.api_calls: Set[str] = set()
        self.data_bindings: Set[str] = set()
        self.has_directives: bool = False
    
    def generate(self) -> str:
        """Generate all JavaScript"""
        self._scan_ast(self.ast)
        self._generate_api_handlers()
        self._generate_data_bindings()
        if self.has_directives:
            self._generate_directive_runtime()
        if self.api_calls or self.data_bindings:
            self._generate_animation_cleanup()
        
        # Author js{...} blocks run last so they can use the generated runtime
        author_js = self._collect_raw_blocks(self.ast, 'js')
        if author_js:
            self.scripts.append('/* Author JS */\n' + '\n\n'.join(author_js))
        
        if not self.scripts:
            return "// No dynamic content"
        
        return '\n\n'.join(self.scripts)
    
    def _collect_raw_blocks(self, node: Any, kind: str) -> List[str]:
        """Collect css{...}/js{...} author block contents of the given kind"""
        blocks: List[str] = []
        if not isinstance(node, dict):
            return blocks
        if node.get('type') == 'RawBlock' and node.get('kind') == kind:
            blocks.append(node.get('value', ''))
        for child in node.get('children', []):
            blocks.extend(self._collect_raw_blocks(child, kind))
        return blocks
    
    def _scan_ast(self, node: Any):
        """Scan AST for special attributes"""
        if not isinstance(node, dict):
            return
        
        if node.get('type') == 'Element':
            attrs = node.get('attributes', {})
            
            # Collect API calls (both ⚡-call and @-call spellings)
            for call_key in ('⚡-call', '@-call'):
                if call_key in attrs:
                    call_val = attrs[call_key]
                    endpoint = call_val
                    if isinstance(call_val, dict):
                        endpoint = call_val.get('endpoint', '')
                    if endpoint:
                        self.api_calls.add(str(endpoint))
            
            # Collect data bindings (both ⚡-data and @-data spellings)
            for data_key in ('⚡-data', '@-data'):
                if data_key in attrs:
                    data_val = attrs[data_key]
                    binding = data_val
                    if isinstance(data_val, dict):
                        binding = data_val.get('key', '')
                    if binding:
                        self.data_bindings.add(str(binding))
            
            # if:/each: client-side directives need the runtime
            if 'if' in attrs or 'each' in attrs:
                self.has_directives = True
        
        # Recurse
        for child in node.get('children', []):
            self._scan_ast(child)
    
    def _generate_api_handlers(self):
        """Generate API handler functions with configurable backend URL"""
        if not self.api_calls:
            return
        
        code = """// Backend API Configuration
// Users can set the API URL in 3 ways (no compiler changes needed):
//
// 1. In your HTML file, add a meta tag:
//    <meta name="api-url" content="https://api.yourdomain.com">
//
// 2. In your HTML file or script, set window variable:
//    <script>window.API_BASE_URL = 'https://api.yourdomain.com';</script>
//
// 3. Create a config.js file and include it before this script:
//    <script src="config.js"></script>
//    window.API_BASE_URL = 'https://api.yourdomain.com';
//
// Priority order (first one found is used):
//   1. window.API_BASE_URL (highest priority)
//   2. meta[name="api-url"] content attribute  
//   3. /api (relative URL - same domain as frontend)
//   4. http://localhost:5000/api (local development default)

const API_BASE_URL = window.API_BASE_URL 
  || (function() {
    const meta = document.querySelector('meta[name="api-url"]');
    if (meta) return meta.getAttribute('content');
    
    // Use relative URL if not on localhost
    if (window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1') {
      return '/api';
    }
    
    // Default to localhost for development
    return 'http://localhost:5000/api';
  })();

console.log('API Configuration - API_BASE_URL:', API_BASE_URL);

// API Handlers (calls backend server)
const apiHandlers = {
"""
        
        for endpoint in sorted(self.api_calls):
            ep = str(endpoint)
            ep_json = json.dumps(ep)                      # safe JS string literal
            ep_path = json.dumps('/' + ep)                # safe URL path literal
            ep_path_slash = json.dumps('/' + ep + '/')
            code += f"""  {ep_json}: async function(element) {{
    try {{
      const plan = element.getAttribute('data-plan');
      const method = (element.getAttribute('data-api-method') || 'POST').toUpperCase();
      const params = element.getAttribute('data-api-params') || '';
      let url = plan 
        ? API_BASE_URL + {ep_path_slash} + plan 
        : API_BASE_URL + {ep_path};
      if (params) url += (url.includes('?') ? '&' : '?') + params;
      
      const isGet = method === 'GET' || method === 'HEAD';
      const response = await fetch(url, {{
        method: method,
        headers: isGet ? {{}} : {{
          'Content-Type': 'application/json',
        }},
        body: isGet ? undefined : JSON.stringify({{ timestamp: new Date().toISOString() }})
      }});
      
      if (!response.ok) throw new Error(`HTTP ${{response.status}}`);
      
      const data = await response.json();
      console.log({ep_json} + ' response:', data);
      
      // Update element with response data
      const parent = element.closest('[data-container]') || element.parentElement;
      if (parent) {{
        const content = document.createElement('div');
        content.className = 'api-response';
        content.textContent = data.message || JSON.stringify(data);
        parent.appendChild(content);
      }}
    }} catch (error) {{
      console.error({ep_json} + ' error:', error);
      element.textContent = 'Error: ' + error.message;
    }}
  }},
"""
        
        code += """};\n
// Auto-trigger API handlers on page load
document.addEventListener('DOMContentLoaded', function() {
  console.log('API_BASE_URL:', API_BASE_URL);
  
  document.querySelectorAll('[data-api-call]').forEach(element => {
    const endpoint = element.getAttribute('data-api-call');
    if (apiHandlers[endpoint]) {
      console.log('Calling API:', endpoint);
      apiHandlers[endpoint](element);
    } else {
      console.warn('No handler for endpoint:', endpoint);
    }
  });
});"""
        
        self.scripts.append(code)
    
    def _generate_data_bindings(self):
        """Generate data binding code"""
        if not self.data_bindings:
            return
        
        code = """// Data Bindings
const dataBindings = {
"""
        
        for binding in sorted(self.data_bindings):
            code += f"""  {json.dumps(str(binding))}: null,
"""
        
        code += """};\n
function updateBinding(key, value) {
  dataBindings[key] = value;
  document.querySelectorAll(`[data-dynamic=${JSON.stringify(key)}]`).forEach(element => {
    element.textContent = value;
    element.dispatchEvent(new CustomEvent('dataUpdate', { detail: { key, value } }));
  });
}\n
// Example: updateBinding('myData', 'new value');
"""
        
        self.scripts.append(code)
    
    def _generate_directive_runtime(self):
        """Runtime for if:/each: client-side directives"""
        code = """// Conditional (if:) and repeat (each:) directives
const __htmlxifyData = () => window.__HTMLXIFY_DATA || {};
const __lookup = (key) => {
  if (typeof dataBindings !== 'undefined' && key in dataBindings) return dataBindings[key];
  const d = __htmlxifyData();
  return key in d ? d[key] : undefined;
};
const __resolvePath = (item, path) =>
  path.split('.').reduce((o, k) => (o == null ? o : o[k]), item);

function __applyIfDirectives() {
  document.querySelectorAll('[data-if]').forEach(el => {
    const key = el.getAttribute('data-if');
    const v = __lookup(key);
    // unresolved keys leave the element visible
    if (v !== undefined && !v) el.style.display = 'none';
  });
}

function __applyEachDirectives() {
  document.querySelectorAll('[data-each]').forEach(tpl => {
    const key = tpl.getAttribute('data-each');
    const raw = __lookup(key);
    const list = Array.isArray(raw) ? raw : (raw == null ? [] : [raw]);
    const parent = tpl.parentNode;
    if (!parent) return;
    const marker = document.createComment('htmlxify-each:' + key);
    parent.insertBefore(marker, tpl);

    const renderItem = (item, index) => {
      const clone = tpl.cloneNode(true);
      clone.removeAttribute('data-each');
      const walker = document.createTreeWalker(clone, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        node.textContent = node.textContent.replace(
          /\\$(item|index)(?:\\.(\\w+))?/g,
          (m, name, prop) => {
            const src = name === 'index' ? index : item;
            const v = prop ? __resolvePath(src, prop) : src;
            return v == null ? '' : String(v);
          }
        );
      }
      return clone;
    };

    list.forEach((item, i) => parent.insertBefore(renderItem(item, i), marker));
    tpl.remove();
  });
}

document.addEventListener('DOMContentLoaded', function() {
  __applyEachDirectives();
  __applyIfDirectives();
});
document.addEventListener('dataUpdate', function() {
  __applyIfDirectives();
});"""
        self.scripts.append(code)
    
    def _generate_animation_cleanup(self):
        """Generate animation cleanup code"""
        code = """// Animation Utilities
const animationUtils = {
  // Remove animation class after animation completes
  removeAnimationClass: function(element, className) {
    element.addEventListener('animationend', function() {
      element.classList.remove(className);
    }, { once: true });
  },
  
  // Prefetch images for animations
  prefetchImages: function(urls) {
    urls.forEach(url => {
      const img = new Image();
      img.src = url;
    });
  },
  
  // Request animation frame for smooth animations
  smoothScroll: function(element, duration = 300) {
    const start = window.scrollY;
    const target = element.offsetTop;
    const distance = target - start;
    const startTime = performance.now();
    
    function easeInOutQuad(t) {
      return t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t;
    }
    
    function scroll(currentTime) {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const ease = easeInOutQuad(progress);
      
      window.scrollTo(0, start + distance * ease);
      
      if (progress < 1) {
        requestAnimationFrame(scroll);
      }
    }
    
    requestAnimationFrame(scroll);
  }
};"""
        
        self.scripts.append(code)


# Test
if __name__ == '__main__':
    test_ast = {
        'type': 'Document',
        'children': [
            {
                'type': 'Element',
                'tag': 'div',
                'id': 'data',
                'classes': [],
                'attributes': {
                    '⚡-call': {'type': 'backend_call', 'endpoint': 'getData'},
                    '⚡-data': {'type': 'dynamic_data', 'key': 'user'}
                },
                'children': []
            }
        ]
    }
    
    gen = JSGenerator(test_ast)
    js = gen.generate()
    
    print("Generated JavaScript:")
    print(js)
