"""
Directive processor - handles set()/use() directive elements.

Directives are ordinary elements with reserved tag names:

    set(title: "Hello", year: 2026)   # defines $title, $year
    use(name: "navbar")               # inlines partials/navbar.htmlxify

$var / ${var} interpolation happens later, in the generators.
"""

import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

from htmlxify.parser.ast_builder import ASTBuilder
from htmlxify.parser.escape_preprocessor import EscapeBlockPreprocessor
from htmlxify.parser.indent_processor import IndentationProcessor

PARTIAL_DIRS = ('partials', '_partials', 'components')
MAX_USE_DEPTH = 10
_VAR_PATTERN = re.compile(r'\$(\w+)|\$\{(\w+)\}')


def interpolate(text: str, variables: Dict[str, Any]) -> str:
    """Replace $name / ${name} with variable values. Unknown names stay literal."""
    def repl(m):
        name = m.group(1) or m.group(2)
        if name in variables:
            return str(variables[name])
        return m.group(0)
    return _VAR_PATTERN.sub(repl, text)


def collect_vars(node: Any, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Walk AST and merge all set(...) directive attributes into a vars dict."""
    if variables is None:
        variables = {}
    if not isinstance(node, dict):
        return variables
    if node.get('type') == 'Element' and node.get('tag') == 'set':
        for key, value in node.get('attributes', {}).items():
            if isinstance(value, dict):
                value = value.get('endpoint') or value.get('key') or ''
            variables[str(key)] = value
    for child in node.get('children', []):
        collect_vars(child, variables)
    return variables


def _iter_elements(node: Any):
    """Yield every Element dict in the tree (pre-order)."""
    if not isinstance(node, dict):
        return
    if node.get('type') == 'Element':
        yield node
    for child in node.get('children', []):
        yield from _iter_elements(child)


def _find_use_elements(children: List[Any]) -> List[Tuple[int, Dict[str, Any]]]:
    """Find (index, element) pairs for use() directives among a children list."""
    found = []
    for i, child in enumerate(children):
        if isinstance(child, dict) and child.get('type') == 'Element' and child.get('tag') == 'use':
            found.append((i, child))
    return found


def _load_partial(name: str, base_dir: Path) -> Optional[Path]:
    for d in PARTIAL_DIRS:
        for suffix in ('.htmlxify', '.htmlx'):
            candidate = base_dir / d / f'{name}{suffix}'
            if candidate.exists():
                return candidate
    # also allow partials next to the file without a subdir
    for suffix in ('.htmlxify', '.htmlx'):
        candidate = base_dir / f'{name}{suffix}'
        if candidate.exists():
            return candidate
    return None


def _compile_partial(path: Path) -> Optional[Dict[str, Any]]:
    """Run the full parse pipeline on a partial file; return its AST."""
    try:
        source = path.read_text(encoding='utf-8')
    except OSError:
        return None
    pp = EscapeBlockPreprocessor()
    processed = pp.preprocess(source)
    try:
        ast = ASTBuilder(processed, path.name).parse()
    except Exception:
        return None
    ast = pp.restore_escape_content(ast)
    return IndentationProcessor().process(ast)


def resolve_uses(node: Any, base_dir: Path, depth: int = 0,
                _seen: Optional[set] = None) -> Any:
    """
    Replace use(name: "x") elements with the children of the matching
    partial file. Partial contents may themselves contain use()/css{}/js{}
    blocks; recursion is depth-limited and cycle-guarded.
    """
    if _seen is None:
        _seen = set()
    if depth > MAX_USE_DEPTH or not isinstance(node, dict):
        return node

    children = node.get('children')
    if not isinstance(children, list):
        return node

    uses = _find_use_elements(children)
    if not uses:
        # still recurse into normal children
        node['children'] = [resolve_uses(c, base_dir, depth, _seen) for c in children]
        return node

    new_children: List[Any] = []
    cursor = 0
    for index, use_el in uses:
        new_children.extend(children[cursor:index])
        cursor = index + 1

        name = None
        attrs = use_el.get('attributes', {})
        if 'name' in attrs:
            name = attrs['name']
        elif attrs:
            name = next(iter(attrs.values()))
        name = str(name).strip() if name else ''

        partial_path = _load_partial(name, base_dir) if name else None
        key = str(partial_path) if partial_path else name
        if partial_path and key not in _seen:
            _seen.add(key)
            partial_ast = _compile_partial(partial_path)
            if partial_ast is not None:
                partial_ast = resolve_uses(partial_ast, partial_path.parent, depth + 1, _seen)
                partial_children = list(partial_ast.get('children', []))
                # use(name: "x", foo: "bar") passes foo as a variable:
                # prepend a synthetic set() so $foo interpolates inside
                extra_vars = {k: v for k, v in attrs.items() if k != 'name'}
                if extra_vars:
                    partial_children.insert(0, {
                        'type': 'Element', 'tag': 'set', 'id': None, 'classes': [],
                        'attributes': extra_vars, 'children': [],
                    })
                # graft: splice partial children in place of the use element
                new_children.extend(partial_children)
                continue
        # unresolved or cyclic: emit a visible placeholder so the failure is obvious
        new_children.append({
            'type': 'Element', 'tag': 'div', 'id': None, 'classes': ['missing-partial'],
            'attributes': {'data-missing-partial': name or ''},
            'children': [{
                'type': 'Text',
                'value': f'[htmlxify] partial not found: {name or "?"}',
            }],
        })

    new_children.extend(children[cursor:])
    node['children'] = [resolve_uses(c, base_dir, depth, _seen) for c in new_children]
    return node


def strip_directives(node: Any) -> Any:
    """Remove set()/use() directive elements from the tree (no visual output)."""
    if not isinstance(node, dict):
        return node
    children = node.get('children')
    if isinstance(children, list):
        node['children'] = [
            strip_directives(c) for c in children
            if not (isinstance(c, dict) and c.get('type') == 'Element'
                    and c.get('tag') in ('set', 'use'))
        ]
    return node
