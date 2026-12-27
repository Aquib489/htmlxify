"""
Escape Block Preprocessor - Handles escape{...} blocks before main parsing
Supports multi-line content including braces, parentheses, and special characters
"""

import re
from typing import Tuple, Dict, Optional, Any, List, Union


class EscapeBlockPreprocessor:
    """
    Preprocesses source code to handle escape blocks and comments.
    
    escape{
        {}
        ()
        ⚡-call
        any special characters #$%^&*()
    }
    
    These blocks are extracted and replaced with unique placeholders,
    then restored after AST building.
    
    Comments (// ...) are stripped from the source.
    """
    
    # 'escape{' must not be glued to a word char (e.g. 'myescape{')
    # and must not contain whitespace before '{' (reserved keyword syntax)
    ESCAPE_PATTERN = re.compile(r'(?<![\w])escape\{', re.MULTILINE)
    
    # Author blocks: 'css{' and 'js{' (glued brace, same rule as escape{).
    # Their raw contents are routed to the .css / .js outputs instead of HTML.
    RAW_BLOCK_PATTERN = re.compile(r'(?<![\w])(css|js)\{', re.MULTILINE)
    
    def __init__(self):
        self.escape_blocks: Dict[str, str] = {}
        self.raw_blocks: Dict[str, Tuple[str, str]] = {}  # placeholder -> (kind, content)
        self.counter = 0
    
    def preprocess(self, source: str) -> str:
        """
        Extract escape blocks and replace with placeholders.
        Returns modified source with placeholders.
        Comments are preserved (not stripped).
        """
        result = source
        # Mask quoted attribute strings so 'escape{' inside them is ignored
        masked = self._mask_quoted_strings(result)
        
        # First, handle escape blocks (before stripping comments inside them)
        while True:
            match = self.ESCAPE_PATTERN.search(masked)
            if not match:
                break
            
            start_pos = match.start()
            brace_start = match.end() - 1  # Position of opening {
            
            # Find matching closing brace (positions are identical in
            # result and masked since masked preserves length)
            content, end_pos = self._find_matching_brace(result, brace_start)
            
            if content is None:
                # No matching brace found, skip this match
                break
            
            # Create placeholder
            placeholder = f"__ESCAPE_BLOCK_{self.counter}__"
            self.escape_blocks[placeholder] = content
            self.counter += 1
            
            # Replace escape{...} with a simple element containing the placeholder
            replacement = f'__escape_placeholder__ {{ {placeholder} }}'
            result = result[:start_pos] + replacement + result[end_pos + 1:]
            masked = masked[:start_pos] + replacement + masked[end_pos + 1:]
        
        # Author blocks: css{...} -> .css output, js{...} -> .js output
        while True:
            match = self.RAW_BLOCK_PATTERN.search(masked)
            if not match:
                break
            
            kind = match.group(1)  # 'css' or 'js'
            start_pos = match.start()
            brace_start = match.end() - 1
            
            content, end_pos = self._find_matching_brace(result, brace_start)
            if content is None:
                break
            
            placeholder = f"__RAW_{kind.upper()}_BLOCK_{self.counter}__"
            self.raw_blocks[placeholder] = (kind, content)
            self.counter += 1
            
            replacement = f'__raw_block__ {{ {placeholder} }}'
            result = result[:start_pos] + replacement + result[end_pos + 1:]
            masked = masked[:start_pos] + replacement + masked[end_pos + 1:]
        
        # Escape parentheses that are not attribute lists, so they can
        # appear literally in text (e.g. "Hi (there)")
        result = self._escape_stray_parens(result)
        
        return result
    
    def _mask_quoted_strings(self, source: str) -> str:
        """
        Return a copy of source where the contents of quoted strings inside
        attribute lists are blanked out. Used so 'escape{' appearing inside
        a string value (e.g. a(title: "escape{x}")) is not treated as a
        block delimiter. Length and line structure are preserved.
        """
        chars = list(source)
        in_attr = False
        attr_depth = 0
        quote = None
        prev_char = ''
        
        for i, ch in enumerate(source):
            if in_attr:
                if quote is not None:
                    if ch == quote:
                        quote = None
                    elif ch != '\n':
                        chars[i] = ' '
                elif ch in ('"', "'"):
                    quote = ch
                    chars[i] = ' '
                elif ch == '(':
                    attr_depth += 1
                elif ch == ')':
                    attr_depth -= 1
                    if attr_depth <= 0:
                        in_attr = False
                        attr_depth = 0
            elif ch == '(' and prev_char and (prev_char.isalnum() or prev_char in '_-'):
                in_attr = True
                attr_depth = 1
            
            prev_char = ch
        
        return ''.join(chars)
    
    def _escape_stray_parens(self, source: str) -> str:
        """
        Escape '(' and ')' that do not open an attribute list.
        
        An attribute list '(' must be glued to the preceding tag/selector
        (e.g. 'div(cls: "x")'). A '(' preceded by whitespace or any other
        character is literal text and is rewritten to the '/(' escape
        sequence (and ')' to '/)') so the grammar accepts it.
        Already-escaped '/(' and '/)' sequences are left untouched.
        """
        out = []
        in_attr = False
        attr_depth = 0
        quote = None
        prev_char = ''
        i = 0
        n = len(source)
        
        while i < n:
            ch = source[i]
            
            if in_attr:
                out.append(ch)
                if quote is not None:
                    if ch == quote:
                        quote = None
                elif ch in ('"', "'"):
                    quote = ch
                elif ch == '(':
                    attr_depth += 1
                elif ch == ')':
                    attr_depth -= 1
                    if attr_depth <= 0:
                        in_attr = False
                        attr_depth = 0
                prev_char = ch
                i += 1
                continue
            
            if ch == '(' and prev_char != '/':
                # Attribute list only when directly attached to a word
                # character (end of tag or selector, e.g. 'div#app.box(')
                if prev_char and (prev_char.isalnum() or prev_char in '_-'):
                    in_attr = True
                    attr_depth = 1
                    out.append(ch)
                else:
                    out.append('/(')
            elif ch == ')' and prev_char != '/':
                out.append('/)')
            else:
                out.append(ch)
            
            prev_char = ch
            i += 1
        
        return ''.join(out)
    
    def _find_matching_brace(self, source: str, start: int) -> Tuple[Optional[str], int]:
        """
        Find the matching closing brace, handling nested braces.
        Returns (content, end_position) or (None, -1) if not found.
        """
        if start >= len(source) or source[start] != '{':
            return None, -1
        
        depth = 1
        pos = start + 1
        content_start = pos
        
        while pos < len(source) and depth > 0:
            char = source[pos]
            if char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
            pos += 1
        
        if depth == 0:
            # Found matching brace
            content = source[content_start:pos - 1]
            return content.strip(), pos - 1
        
        return None, -1
    
    def restore_escape_content(self, ast: Dict[str, Any]) -> Dict[str, Any]:
        """
        Walk the AST and restore escape block content.
        """
        result = self._walk_and_restore(ast)
        return result if isinstance(result, dict) else ast
    
    def _walk_and_restore(self, node: Any) -> Any:
        """Recursively walk AST and restore escape placeholders"""
        if isinstance(node, dict):
            # Check if this is a raw author block placeholder
            if node.get('tag') == '__raw_block__':
                children = node.get('children', [])
                if children and isinstance(children[0], dict):
                    text_value = children[0].get('value', '')
                    if text_value in self.raw_blocks:
                        kind, content = self.raw_blocks[text_value]
                        return {
                            'type': 'RawBlock',
                            'kind': kind,
                            'value': content,
                            'children': []
                        }
            
            # Check if this is a placeholder element
            if node.get('tag') == '__escape_placeholder__':
                # Convert to Text node with raw content
                children = node.get('children', [])
                if children and isinstance(children[0], dict):
                    text_value = children[0].get('value', '')
                    # Check if it's a placeholder
                    if text_value in self.escape_blocks:
                        return {
                            'type': 'Text',
                            'value': self.escape_blocks[text_value],
                            'raw': True
                        }
            
            # Check Text nodes for placeholders
            if node.get('type') == 'Text':
                value = node.get('value', '')
                if value in self.escape_blocks:
                    return {
                        'type': 'Text',
                        'value': self.escape_blocks[value],
                        'raw': True
                    }
            
            # Recursively process children
            new_node = {}
            for key, value in node.items():
                if key == 'children' and isinstance(value, list):
                    new_children = []
                    for child in value:
                        restored = self._walk_and_restore(child)
                        if restored is not None:
                            new_children.append(restored)
                    new_node[key] = new_children
                else:
                    new_node[key] = self._walk_and_restore(value)
            return new_node
        
        elif isinstance(node, list):
            return [self._walk_and_restore(item) for item in node if item is not None]
        
        return node
