"""
Server-side (compile-time) logic for htmlxify.

Runs as a text preprocessor BEFORE the Lark parse, so directives can
add/remove/repeat arbitrary markup. Syntax:

    set(name: "value", count: 3, items: '["a", "b"]')   # vars for expressions
    @if(count > 2) { ...markup... }                      # kept or dropped at compile time
    @each(item: items) { ...markup with $item / $item.field / $index... }

Expressions are evaluated by a safe AST walker (no eval()): literals,
$vars, arithmetic, comparisons, boolean ops, subscripts, dict/attr
access, and a small whitelist of functions (len, str, int, range, ...).
Numeric-looking strings are coerced in arithmetic/comparisons.
"""

import ast
import json
import operator
import re
from typing import Any, Dict, Optional

_NUMERIC_STR = re.compile(r'^-?\d+(\.\d+)?$')

# ---------------------------------------------------------------------------
# Safe expression evaluator
# ---------------------------------------------------------------------------

_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
_CMP_OPS = {
    ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
    ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
    ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg, ast.Not: operator.not_}
_ALLOWED_CALLS = {
    'len': len, 'str': str, 'int': int, 'float': float, 'bool': bool,
    'abs': abs, 'round': round, 'min': min, 'max': max, 'sum': sum,
    'list': list, 'tuple': tuple, 'range': range, 'sorted': sorted,
    'reversed': reversed, 'any': any, 'all': all, 'enumerate': enumerate,
    'join': lambda sep, xs: sep.join(str(x) for x in xs),
    'upper': lambda s: str(s).upper(), 'lower': lambda s: str(s).lower(),
    'trim': lambda s: str(s).strip(), 'json': lambda s: json.loads(str(s)),
}


def _is_num_str(v: Any) -> bool:
    return isinstance(v, str) and bool(_NUMERIC_STR.match(v.strip()))


def _coerce_pair(a: Any, b: Any):
    """Coerce numeric-looking strings so '5' > 2 works."""
    if _is_num_str(a) and _is_num_str(b):
        return float(a), float(b)
    if _is_num_str(a) and isinstance(b, (int, float)) and not isinstance(b, bool):
        return float(a), b
    if _is_num_str(b) and isinstance(a, (int, float)) and not isinstance(a, bool):
        return a, float(b)
    return a, b


def _dig(obj: Any, key: Any) -> Any:
    """obj[key] for mappings/sequences, getattr fallback."""
    if isinstance(obj, dict):
        return obj.get(key)
    try:
        return obj[key]
    except Exception:
        return getattr(obj, str(key), None)


def _eval_node(node: ast.AST, env: Dict[str, Any]) -> Any:
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in ('True', 'False', 'None'):
            return {'True': True, 'False': False, 'None': None}[node.id]
        if node.id in env:
            return env[node.id]
        raise NameError(f'unknown name: {node.id}')
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        a, b = _eval_node(node.left, env), _eval_node(node.right, env)
        a, b = _coerce_pair(a, b)
        return _BIN_OPS[type(node.op)](a, b)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand, env))
    if isinstance(node, ast.BoolOp):
        vals = [_eval_node(v, env) for v in node.values]
        if isinstance(node.op, ast.And):
            return all(vals)
        return any(vals)
    if isinstance(node, ast.Compare):
        left = _eval_node(node.left, env)
        for op, comp in zip(node.ops, node.comparators):
            right = _eval_node(comp, env)
            if type(op) in _CMP_OPS:
                l, r = _coerce_pair(left, right)
                if not _CMP_OPS[type(op)](l, r):
                    return False
            else:
                return False
            left = right
        return True
    if isinstance(node, ast.IfExp):
        return _eval_node(node.body if _eval_node(node.test, env) else node.orelse, env)
    if isinstance(node, ast.Subscript):
        obj = _eval_node(node.value, env)
        sl = node.slice
        if isinstance(sl, ast.Slice):
            return obj[slice(_eval_node(sl.lower, env) if sl.lower else None,
                             _eval_node(sl.upper, env) if sl.upper else None,
                             _eval_node(sl.step, env) if sl.step else None)]
        key = _eval_node(sl, env)
        return _dig(obj, key)
    if isinstance(node, ast.Attribute):
        return _dig(_eval_node(node.value, env), node.attr)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return [_eval_node(e, env) for e in node.elts]
    if isinstance(node, ast.Dict):
        return {_eval_node(k, env): _eval_node(v, env)
                for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _ALLOWED_CALLS:
            raise ValueError('function not allowed')
        args = [_eval_node(a, env) for a in node.args]
        kwargs = {kw.arg: _eval_node(kw.value, env) for kw in node.keywords}
        return _ALLOWED_CALLS[node.func.id](*args, **kwargs)
    raise ValueError(f'unsupported expression: {type(node).__name__}')


def eval_expr(expr: str, env: Dict[str, Any]) -> Any:
    """Evaluate a compile-time expression string against env (vars)."""
    tree = ast.parse(expr.strip(), mode='eval')
    return _eval_node(tree.body, env)


# ---------------------------------------------------------------------------
# Text-level preprocessing
# ---------------------------------------------------------------------------

class ServerLogicPreprocessor:
    """Expands @if/@each blocks and tracks set() vars at compile time.
    Pass initial_vars (e.g. use() props) to seed the expression scope."""

    def __init__(self, initial_vars: Optional[Dict[str, Any]] = None):
        self._vars: Dict[str, Any] = dict(initial_vars or {})

    def preprocess(self, source: str) -> str:
        # Strip full-line // comments before directive processing.
        # Runs after escape/css/js extraction, so raw blocks are safe.
        source = re.sub(r'(?m)^[ \t]*//[^\n]*', '', source)
        return self._process(source)

    # -- scanning helpers ----------------------------------------------------

    @staticmethod
    def _match_paren(text: str, start: int, open_ch: str, close_ch: str) -> int:
        """Index of the close char matching text[start]==open_ch, quote-aware."""
        depth = 0
        quote = None
        i = start
        while i < len(text):
            c = text[i]
            if quote:
                if c == '\\':
                    i += 2
                    continue
                if c == quote:
                    quote = None
            elif c in '"\'':
                quote = c
            elif c == open_ch:
                depth += 1
            elif c == close_ch:
                depth -= 1
                if depth == 0:
                    return i
            i += 1
        return -1

    @staticmethod
    def _match_brace(text: str, start: int) -> int:
        """Like _match_paren for {} blocks (markup bodies)."""
        return ServerLogicPreprocessor._match_paren(text, start, '{', '}')

    @staticmethod
    def _split_attrs(argstr: str) -> Dict[str, str]:
        """Split 'a: 1, b: "x,y"' into {'a':'1','b':'"x,y"'} respecting quotes."""
        out = {}
        depth = 0
        quote = None
        cur = ''
        parts = []
        i = 0
        while i < len(argstr):
            c = argstr[i]
            if quote:
                cur += c
                if c == '\\' and i + 1 < len(argstr):
                    cur += argstr[i + 1]
                    i += 2
                    continue
                if c == quote:
                    quote = None
            elif c in '"\'':
                quote = c
                cur += c
            elif c in '([{':
                depth += 1
                cur += c
            elif c in ')]}':
                depth -= 1
                cur += c
            elif c == ',' and depth == 0:
                parts.append(cur)
                cur = ''
            else:
                cur += c
            i += 1
        if cur.strip():
            parts.append(cur)
        for p in parts:
            if ':' in p:
                k, v = p.split(':', 1)
                out[k.strip()] = v.strip()
        return out

    @staticmethod
    def _unquote(v: str) -> Any:
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
            return v[1:-1]
        return v

    def _coerce_set_value(self, raw: str) -> Any:
        """set() values: try JSON/literal first (lists, dicts, numbers),
        else keep the unquoted string."""
        v = self._unquote(raw)
        if isinstance(v, str):
            for loader in (json.loads,):
                try:
                    return loader(v)
                except Exception:
                    pass
            try:
                val = ast.literal_eval(v)
                if isinstance(val, (int, float, bool, list, tuple, dict, set)):
                    return val
            except Exception:
                pass
        return v

    # -- main processor ------------------------------------------------------

    # set() stays line-anchored (it's an element); @if/@each/@unless may
    # appear anywhere a statement can, but not inside words like 'subset('
    # or emails like 'a@if('. Do not use them inside quoted attr values.
    _TOKEN_RE = re.compile(
        r'(?m)^[ \t]*set\s*\(|(?<![\w@])(@if|@each|@unless)\s*\(')

    def _process(self, text: str, env: Optional[Dict[str, Any]] = None) -> str:
        if env is None:
            env = self._vars
        out = []
        pos = 0
        while True:
            m = self._TOKEN_RE.search(text, pos)
            if not m:
                out.append(text[pos:])
                break
            out.append(text[pos:m.start()])
            kind = m.group(1)
            is_set = kind is None
            if is_set:
                kind = 'set'
            paren_start = text.index('(', m.start())
            paren_end = self._match_paren(text, paren_start, '(', ')')
            if paren_end == -1:
                out.append(text[m.start():])
                break
            argstr = text[paren_start + 1:paren_end]
            # optional whitespace then '{' body
            j = paren_end + 1
            while j < len(text) and text[j] in ' \t\r\n':
                j += 1
            if kind == 'set':
                for k, v in self._split_attrs(argstr).items():
                    env[k] = self._coerce_set_value(v)
                # keep set() element so collect_vars/html_gen still see it
                out.append(text[m.start():paren_end + 1])
                pos = paren_end + 1
                continue
            if j >= len(text) or text[j] != '{':
                out.append(text[m.start():paren_end + 1])
                pos = paren_end + 1
                continue
            brace_end = self._match_brace(text, j)
            if brace_end == -1:
                out.append(text[m.start():])
                break
            body = text[j + 1:brace_end]
            if kind == '@if' or kind == '@unless':
                try:
                    cond = eval_expr(argstr, env)
                except Exception:
                    cond = False
                if kind == '@unless':
                    cond = not cond
                if cond:
                    out.append(self._process(body, env))
                pos = brace_end + 1
                continue
            # @each(item: expr) or @each(item: expr, index: idx)
            attrs = self._split_attrs(argstr)
            item_name = next(iter(attrs), 'item')
            expr = attrs[item_name]
            idx_name = attrs.get('index')
            try:
                seq = eval_expr(expr, env)
            except Exception:
                seq = []
            if isinstance(seq, dict):
                seq = list(seq.values())
            try:
                seq = list(seq)
            except TypeError:
                seq = []
            for i, element in enumerate(seq):
                scope = dict(env)
                scope[item_name] = element
                if idx_name:
                    scope[idx_name] = i
                # textual $item / $item.field / $index substitution
                rendered = self._substitute_items(body, item_name, idx_name, element, i)
                out.append(self._process(rendered, scope))
            pos = brace_end + 1
        return ''.join(out)

    @staticmethod
    def _substitute_items(body: str, item_name: str, idx_name: Optional[str],
                          element: Any, index: int) -> str:
        """Replace $item / $item.field / $index in the block body."""
        def field_val(path: str):
            cur = element
            for part in path.split('.'):
                if isinstance(cur, dict):
                    cur = cur.get(part)
                else:
                    cur = getattr(cur, part, None)
                if cur is None:
                    return None
            return cur

        # $item.field first so $index isn't shadowed when item is named 'index'
        pattern = re.compile(
            r'\$' + re.escape(item_name) + r'\b(?:\.([\w.]+))?|\$index\b')

        def render(v):
            if v is None:
                return 'null'
            if isinstance(v, bool):
                return 'true' if v else 'false'
            if isinstance(v, (dict, list)):
                return json.dumps(v)
            return str(v)

        def repl(m):
            if m.group(0) == '$index' and item_name != 'index':
                return str(index)
            path = m.group(1)
            return render(field_val(path) if path else element)

        return pattern.sub(repl, body)
