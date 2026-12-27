"""
HTML Generator - Converts AST to secure HTML
Security: All text is HTML-escaped to prevent XSS
"""

import html as html_escape_module
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple
import json

from htmlxify.utils.directives import interpolate


class HTMLGenerator:
    """
    Generates HTML from AST with security features:
    - Automatic HTML escaping
    - XSS prevention
    - Source map generation for debugging
    - Proper handling of void (self-closing) elements
    """
    
    # HTML5 void elements - these cannot have closing tags
    VOID_ELEMENTS = frozenset({
        'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
        'link', 'meta', 'param', 'source', 'track', 'wbr',
        # Deprecated but still valid
        'command', 'keygen', 'menuitem'
    })
    
    # Attributes whose values are URLs and must be scheme-checked
    URL_ATTRIBUTES = frozenset({
        'href', 'src', 'action', 'formaction', 'poster', 'cite',
        'background', 'longdesc', 'profile', 'usemap', 'manifest',
        'xlink:href', 'data', 'ping', 'srcset', 'imagesrcset', 'icon'
    })
    
    # Raster image data: URLs allowed only in image-loading attributes
    _SAFE_DATA_IMAGE = re.compile(
        r'data:image/(png|gif|jpe?g|webp|bmp|x-icon|vnd\.microsoft\.icon)[;,]'
    )
    
    # Attributes that carry comma-separated URL lists
    _MULTI_URL_ATTRS = frozenset({'srcset', 'imagesrcset', 'ping'})
    
    def __init__(self, ast: Dict[str, Any], filename: str):
        self.ast = ast
        self.filename = filename
        self.output: List[str] = []
        self.current_line = 0
        self.vars: Dict[str, Any] = ast.get('vars', {}) if isinstance(ast, dict) else {}
    
    def generate(self) -> Tuple[str, str]:
        """
        Generate HTML and source map.
        Returns: (html_string, source_map_json)
        """
        # Start with doctype
        self.output.append('<!DOCTYPE html>\n')
        self.current_line += 1
        
        # Generate from AST
        self._generate_node(self.ast)
        
        # Combine output
        html_code = ''.join(self.output)
        html_code = self._inject_asset_tags(html_code)
        
        # Simple source map (line mappings only)
        source_map = json.dumps({
            "version": 3,
            "file": self.filename.replace('.htmlxify', '.html'),
            "sources": [self.filename],
            "names": [],
            "mappings": ""
        })
        
        return html_code, source_map
    
    def _inject_asset_tags(self, html_code: str) -> str:
        """
        Reference the sibling .css/.js files the compiler emits alongside
        the .html, so generated pages are styled and interactive out of
        the box. Skips injection if the author already linked a stylesheet
        or included a <script> tag themselves.
        """
        stem = Path(self.filename).stem
        css_href = f'{stem}.css'
        js_src = f'{stem}.js'
        
        # Stylesheet link
        if 'rel="stylesheet"' not in html_code and css_href not in html_code:
            link_tag = f'  <link rel="stylesheet" href="{css_href}">\n'
            if '</head>' in html_code:
                html_code = html_code.replace('</head>', link_tag + '  </head>', 1)
            elif '<head' not in html_code:
                # Fragment-style output: put it right after the doctype
                html_code = html_code.replace(
                    '<!DOCTYPE html>\n', '<!DOCTYPE html>\n' + link_tag, 1
                )
        
        # Script tag
        if '<script' not in html_code:
            script_tag = f'<script src="{js_src}"></script>\n'
            if '</body>' in html_code:
                html_code = html_code.replace('</body>', '  ' + script_tag + '</body>', 1)
            elif '</html>' in html_code:
                html_code = html_code.replace('</html>', script_tag + '</html>', 1)
            else:
                html_code += script_tag
        
        return html_code
    
    def _generate_node(self, node: Any, depth: int = 0):
        """Recursively generate HTML from node"""
        if not isinstance(node, dict):
            return
        
        node_type = node.get('type')
        
        if node_type in ('Document', 'Root'):
            # Generate children
            for child in node.get('children', []):
                self._generate_node(child, depth)
        
        elif node_type == 'Element':
            # Directive elements produce no HTML of their own
            if node.get('tag') not in ('set', 'use'):
                self._generate_element(node, depth)
        
        elif node_type == 'Text':
            self._generate_text(node)
    
    def _generate_element(self, node: Dict[str, Any], depth: int):
        """Generate HTML element"""
        indent = '  ' * depth
        tag = node.get('tag', 'div').lower()
        is_void = tag in self.VOID_ELEMENTS
        
        # Opening tag
        self.output.append(f'{indent}<{tag}')
        
        # ID attribute
        if node.get('id'):
            safe_id = html_escape_module.escape(node['id'], quote=True)
            self.output.append(f' id="{safe_id}"')
        
        # Classes
        if node.get('classes'):
            classes = ' '.join(node['classes'])
            safe_classes = html_escape_module.escape(classes, quote=True)
            self.output.append(f' class="{safe_classes}"')
        
        # Other attributes
        self._generate_attributes(node.get('attributes', {}))
        
        # For void elements, close with > and no closing tag
        if is_void:
            self.output.append('>\n')
            self.current_line += 1
            return
        
        self.output.append('>')
        
        # Children
        has_children = node.get('children')
        if has_children:
            self.output.append('\n')
            self.current_line += 1
            
            for child in has_children:
                self._generate_node(child, depth + 1)
            
            self.output.append(f'{indent}')
        
        # Closing tag
        self.output.append(f'</{tag}>\n')
        self.current_line += 1
    
    def _generate_attributes(self, attrs: Dict[str, Any]):
        """Generate HTML attributes"""
        # HTML5 boolean attributes - rendered without value
        BOOLEAN_ATTRS = {
            'disabled', 'checked', 'readonly', 'required', 'autofocus',
            'autoplay', 'controls', 'loop', 'muted', 'default', 'defer',
            'async', 'hidden', 'ismap', 'multiple', 'novalidate', 'open',
            'reversed', 'selected', 'allowfullscreen', 'formnovalidate',
            'itemscope', 'nomodule', 'playsinline'
        }
        
        has_api_call = any(k in attrs for k in ('⚡-call', '@-call'))
        has_fetch = 'fetch' in attrs
        
        for key, value in attrs.items():
            # Compile-time-only attribute consumed by css_gen
            if str(key) == 'animate':
                continue
            
            # Client-side directives: if:/each: -> data attributes for the JS runtime
            if str(key) in ('if', 'each'):
                safe_val = html_escape_module.escape(interpolate(str(value), self.vars), quote=True)
                self.output.append(f' data-{key}="{safe_val}"')
                continue
            
            # fetch: data source -> fetched on load into a binding
            if str(key) == 'fetch':
                safe_val = html_escape_module.escape(interpolate(str(value), self.vars), quote=True)
                self.output.append(f' data-fetch="{safe_val}"')
                continue
            
            if str(key) == 'into' and (has_fetch or has_api_call):
                safe_val = html_escape_module.escape(interpolate(str(value), self.vars), quote=True)
                self.output.append(f' data-into="{safe_val}"')
                continue
            
            # route: hash routing -> shown only when location.hash matches
            if str(key) == 'route':
                safe_val = html_escape_module.escape(interpolate(str(value), self.vars), quote=True)
                self.output.append(f' data-route="{safe_val}"')
                continue
            
            # refresh: poll interval in seconds for fetch: sources
            if str(key) == 'refresh' and has_fetch:
                safe_val = html_escape_module.escape(interpolate(str(value), self.vars), quote=True)
                self.output.append(f' data-refresh="{safe_val}"')
                continue
            
            # API call / fetch options
            if (has_api_call or has_fetch) and str(key) in ('method', 'params'):
                safe_val = html_escape_module.escape(interpolate(str(value), self.vars), quote=True)
                self.output.append(f' data-api-{key}="{safe_val}"')
                continue
            
            # SECURITY: reject dangerous URL schemes (javascript:, vbscript:, data:)
            if str(key).lower() in self.URL_ATTRIBUTES and not self._is_safe_url(str(key).lower(), value):
                continue
            
            # Handle both ⚡-call and @-call (alias)
            if key == '⚡-call' or key == '@-call':
                # Backend API call - convert to data attribute
                if isinstance(value, dict):
                    endpoint = value.get('endpoint', '')
                else:
                    endpoint = str(value)
                endpoint = interpolate(endpoint, self.vars)
                
                safe_endpoint = html_escape_module.escape(endpoint, quote=True)
                self.output.append(f' data-api-call="{safe_endpoint}"')
            
            # Handle both ⚡-data and @-data (alias)
            elif key == '⚡-data' or key == '@-data':
                # Dynamic data binding - mark for JS
                if isinstance(value, dict):
                    data_key = value.get('key', '')
                else:
                    data_key = str(value)
                data_key = interpolate(data_key, self.vars)
                
                safe_key = html_escape_module.escape(data_key, quote=True)
                self.output.append(f' data-dynamic="{safe_key}"')
            
            elif value is True or (key.lower() in BOOLEAN_ATTRS and value is True):
                # Boolean attribute - render without value
                safe_key = html_escape_module.escape(str(key), quote=True)
                self.output.append(f' {safe_key}')
            
            else:
                # Regular attribute with value ($var interpolation applies)
                safe_key = html_escape_module.escape(str(key), quote=True)
                safe_value = html_escape_module.escape(
                    interpolate(str(value), self.vars), quote=True
                )
                self.output.append(f' {safe_key}="{safe_value}"')
    
    def _is_safe_url(self, attr_key: str, value: Any) -> bool:
        """Check a URL attribute value for dangerous schemes."""
        if attr_key in self._MULTI_URL_ATTRS:
            # Comma-separated URL lists: check each entry individually
            for part in str(value).split(','):
                tokens = part.strip().split(None, 1)
                if tokens and not self._check_url_scheme(attr_key, tokens[0]):
                    return False
            return True
        return self._check_url_scheme(attr_key, value)
    
    def _check_url_scheme(self, attr_key: str, value: Any) -> bool:
        """
        Check a single URL for dangerous schemes.
        Whitespace/control characters are stripped before checking so
        obfuscation like 'java\tscript:' is still caught.
        """
        normalized = re.sub(r'[\x00-\x20]+', '', str(value)).lower()
        
        if normalized.startswith(('javascript:', 'vbscript:')):
            return False
        
        if normalized.startswith('data:'):
            # data: URLs are only allowed for raster images in src/poster
            return attr_key in ('src', 'poster') and bool(
                self._SAFE_DATA_IMAGE.match(normalized)
            )
        
        return True
    
    def _generate_text(self, node: Dict[str, Any]):
        """Generate text node - escaped by default, raw if marked"""
        text = node.get('value', '')
        
        # Check if this is raw content from escape block
        if node.get('raw', False):
            # Raw content - output as-is without escaping
            self.output.append(text)
        else:
            # SECURITY: Escape HTML entities to prevent XSS
            safe_text = html_escape_module.escape(interpolate(text, self.vars))
            self.output.append(safe_text)


# Test
if __name__ == '__main__':
    test_ast = {
        'type': 'Document',
        'children': [
            {
                'type': 'Element',
                'tag': 'div',
                'id': 'container',
                'classes': ['main', 'wrapper'],
                'attributes': {
                    '⚡-call': {'type': 'backend_call', 'endpoint': 'getData'}
                },
                'children': [
                    {
                        'type': 'Element',
                        'tag': 'h1',
                        'id': None,
                        'classes': [],
                        'attributes': {},
                        'children': [
                            {
                                'type': 'Text',
                                'value': 'Hello <script>alert("XSS")</script>'  # Should be escaped
                            }
                        ]
                    }
                ]
            }
        ]
    }
    
    gen = HTMLGenerator(test_ast, 'test.htmlxify')
    html, source_map = gen.generate()
    
    print("Generated HTML:")
    print(html)
    print("\nNotice: <script> tag is escaped to &lt;script&gt; - XSS prevented!")
