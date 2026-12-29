"""
Regression tests for bugs fixed in 1.0.5 / 1.0.6
"""

import pytest
from pathlib import Path
from htmlxify.parser.ast_builder import ASTBuilder
from htmlxify.parser.escape_preprocessor import EscapeBlockPreprocessor
from htmlxify.parser.indent_processor import IndentationProcessor
from htmlxify.validator.semantic import SemanticValidator
from htmlxify.generators.html_gen import HTMLGenerator
from htmlxify.generators.css_gen import CSSGenerator
from htmlxify.generators.js_gen import JSGenerator


def compile_src(source: str):
    """Full pipeline: preprocess -> parse -> restore -> indent -> generate"""
    pp = EscapeBlockPreprocessor()
    pre = pp.preprocess(source)
    ast = pp.restore_escape_content(ASTBuilder(pre, 'test').parse())
    ast = IndentationProcessor().process(ast)
    html, _ = HTMLGenerator(ast, 'test').generate()
    css = CSSGenerator(ast).generate()
    js = JSGenerator(ast).generate()
    return ast, html, css, js


# ---------- Selector order (1.0.5) ----------

def test_id_before_class():
    ast, *_ = compile_src('div#app.box { Hi }')
    el = ast['children'][0]
    assert el['id'] == 'app'
    assert el['classes'] == ['box']


def test_class_before_id():
    ast, *_ = compile_src('div.box#app { Hi }')
    el = ast['children'][0]
    assert el['id'] == 'app'
    assert el['classes'] == ['box']


def test_mixed_selector_order():
    ast, *_ = compile_src('div.a#x.b { Hi }')
    el = ast['children'][0]
    assert el['id'] == 'x'
    assert el['classes'] == ['a', 'b']


# ---------- Parentheses in text (1.0.5) ----------

def test_parens_in_text():
    ast, html, *_ = compile_src('p { Hi (there) }')
    text = ast['children'][0]['children'][0]
    assert text['value'] == 'Hi (there)'
    assert '(there)' in html


def test_parens_not_turned_into_element():
    ast, *_ = compile_src('p { Hi (there) }')
    children = ast['children'][0]['children']
    assert all(c['type'] == 'Text' for c in children)


# ---------- Whitespace preservation (1.0.5) ----------

def test_slash_not_spaced():
    ast, *_ = compile_src('p { and/or }')
    assert ast['children'][0]['children'][0]['value'] == 'and/or'


def test_comma_not_spaced():
    ast, *_ = compile_src('p { Hello, world }')
    assert ast['children'][0]['children'][0]['value'] == 'Hello, world'


def test_multi_space_preserved():
    ast, *_ = compile_src('p { a  b }')
    assert 'a  b' in ast['children'][0]['children'][0]['value']


# ---------- URL sanitization (1.0.5/1.0.6) ----------

def test_javascript_href_dropped():
    _, html, *_ = compile_src('a(href: "javascript:alert(1)") { x }')
    assert 'javascript:' not in html
    assert 'href="javascript' not in html


def test_javascript_href_obfuscated_dropped():
    _, html, *_ = compile_src('a(href: "java\tscript:alert(1)") { x }')
    assert 'javascript:' not in html.replace('\t', '')
    assert 'href="java' not in html


def test_vbscript_dropped():
    _, html, *_ = compile_src('a(href: "vbscript:msgbox(1)") { x }')
    assert 'vbscript' not in html


def test_https_kept():
    _, html, *_ = compile_src('a(href: "https://example.com") { x }')
    assert 'href="https://example.com"' in html


def test_data_html_dropped():
    _, html, *_ = compile_src('a(href: "data:text/html,<script>x</script>") { x }')
    assert 'data:text/html' not in html


def test_data_image_src_kept():
    _, html, *_ = compile_src('img(src: "data:image/png;base64,AAAA")')
    assert 'data:image/png' in html


def test_srcset_javascript_dropped():
    _, html, *_ = compile_src('img(srcset: "ok.png 1x, javascript:alert(1) 2x")')
    assert 'srcset' not in html


# ---------- JS generator aliases & escaping (1.0.6) ----------

def test_at_call_generates_handler():
    _, _, _, js = compile_src('button(@-call: "getData") { go }')
    assert 'apiHandlers' in js
    assert 'getData' in js


def test_at_data_generates_binding():
    _, _, _, js = compile_src('div(@-data: "userInfo") { x }')
    assert 'dataBindings' in js
    assert 'userInfo' in js


def test_endpoint_with_quote_is_js_safe():
    _, _, _, js = compile_src('button(⚡-call: "get\'Data") { go }')
    assert '"get\'Data"' in js  # json.dumps double-quoted literal


def test_empty_js_output():
    assert JSGenerator({'type': 'Root', 'children': []}).generate().strip() == '// No dynamic content'


# ---------- CSS animate (1.0.6) ----------

def test_animate_custom_name_gets_keyframes():
    _, _, css, _ = compile_src('div(animate: "myAnim 2s ease-in") { x }')
    assert '@keyframes myAnim' in css
    assert 'animation: myAnim 2s ease-in' in css


def test_animate_builtin_name_no_duplicate_keyframes():
    _, _, css, _ = compile_src('div(animate: "fade 1s") { x }')
    assert css.count('@keyframes fade') == 1  # only the DEFAULT_STYLES one


def test_animate_injection_sanitized():
    _, _, css, _ = compile_src('div(animate: "x; } body { display:none") { x }')
    assert 'display:none' not in css


# ---------- Grammar fixes (1.0.5/1.0.6) ----------

def test_empty_attribute_list():
    _, html, *_ = compile_src('div() { x }')
    assert '<div>' in html


def test_bare_word_in_body_is_text():
    ast, *_ = compile_src('p { hello }')
    child = ast['children'][0]['children'][0]
    assert child['type'] == 'Text'
    assert child['value'] == 'hello'


def test_bare_void_tag_is_element():
    ast, html, *_ = compile_src('p { br }')
    child = ast['children'][0]['children'][0]
    assert child['type'] == 'Element'
    assert child['tag'] == 'br'
    assert '<br>' in html


def test_bare_void_tag_variants():
    for tag in ('hr', 'img', 'input', 'wbr'):
        ast, html, *_ = compile_src(f'p {{ {tag} }}')
        child = ast['children'][0]['children'][0]
        assert child['type'] == 'Element' and child['tag'] == tag, tag


def test_english_word_void_tag_stays_text():
    # 'link' is a common English word - bare use stays text
    ast, *_ = compile_src('p { link }')
    child = ast['children'][0]['children'][0]
    assert child['type'] == 'Text'
    assert child['value'] == 'link'


def test_ambiguous_void_tags_require_explicit_element_syntax():
    for tag in ('link', 'source', 'track', 'area', 'base', 'param'):
        ast, *_ = compile_src(f'p {{ {tag} }}')
        assert ast['children'][0]['children'][0]['type'] == 'Text', tag
        ast, *_ = compile_src(f'p {{ {tag}() }}')
        child = ast['children'][0]['children'][0]
        assert child['type'] == 'Element' and child['tag'] == tag, tag


def test_void_tag_with_attrs_still_element():
    ast, *_ = compile_src('p { input(type: "text") }')
    child = ast['children'][0]['children'][0]
    assert child['type'] == 'Element'
    assert child['attributes'] == {'type': 'text'}


def test_escape_block_br_stays_raw_text():
    ast, *_ = compile_src('pre { escape{ br } }')
    child = ast['children'][0]['children'][0]
    assert child['type'] == 'Text'
    assert child.get('raw') is True


# ---------- Escape block preprocessor (1.0.6) ----------

def test_myescape_not_treated_as_block():
    pp = EscapeBlockPreprocessor()
    pre = pp.preprocess('p { myescape{ stuff } }')
    assert '__escape_placeholder__' not in pre


def test_escape_inside_attr_string_untouched():
    pp = EscapeBlockPreprocessor()
    pre = pp.preprocess('a(title: "escape{x}") { y }')
    assert '__escape_placeholder__' not in pre
    assert 'escape{x}' in pre


def test_real_escape_block_still_works():
    _, html, *_ = compile_src('pre { escape{ {} () raw <b> } }')
    assert '{} () raw <b>' in html


def test_escape_with_space_is_element_not_block():
    # 'escape {' (space before brace) is parsed as an <escape> element
    ast, *_ = compile_src('p { escape { x } }')
    el = ast['children'][0]['children'][0]
    assert el['type'] == 'Element'
    assert el['tag'] == 'escape'


# ---------- Meta / validator (1.0.6) ----------

def test_meta_line_populated():
    ast = ASTBuilder('div {\n  span { x }\n}', 't').parse()
    span = ast['children'][0]['children'][0]
    assert span['meta']['line'] == 2


def test_validator_reports_line():
    ast = ASTBuilder('div {\n  span(bogus) { y }\n}', 't').parse()
    v = SemanticValidator(ast, 't')
    assert not v.validate()
    assert v.errors[0].line == 2


# ---------- File extensions ----------

def test_output_naming(tmp_path):
    import subprocess, sys, shutil
    cli = shutil.which('htmlxify')
    src = tmp_path / 'page.htmlxify'
    src.write_text('div { Hello }', encoding='utf-8')
    cmd = [cli, str(src), str(tmp_path / 'out')] if cli else \
        [sys.executable, '-m', 'htmlxify.cli', str(src), str(tmp_path / 'out')]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = tmp_path / 'out'
    for ext in ('.html', '.css', '.js', '.html.map'):
        assert (out / f'page{ext}').exists(), f'missing page{ext}'
    assert not (out / 'page.htmlify').exists()
    assert not (out / 'page.cssify').exists()
    assert not (out / 'page.jsify').exists()


# ---------- Asset linking (10.8) ----------

def test_html_links_css_and_js():
    _, html, *_ = compile_src('html { head { title { T } } body { p { Hi } } }')
    assert 'rel="stylesheet"' in html
    assert 'href="test.css"' in html
    assert '<script src="test.js"></script>' in html


def test_no_duplicate_assets_when_user_links():
    _, html, *_ = compile_src(
        'html { head { link(rel: "stylesheet", href: "custom.css") } body { p { Hi } } }'
    )
    # author's own stylesheet wins; compiler doesn't add a second one
    assert html.count('rel="stylesheet"') == 1
    assert 'test.css' not in html


# ---------- Author css{}/js{} blocks (1.1.0) ----------

def test_css_block_goes_to_stylesheet():
    _, html, css, js = compile_src('css{ .x { color: red; } }')
    assert '/* Author CSS */' in css
    assert '.x { color: red; }' in css
    assert '.x' not in html


def test_js_block_goes_to_script():
    _, html, css, js = compile_src("js{ console.log('hi'); }")
    assert '/* Author JS */' in js
    assert "console.log('hi');" in js
    assert 'console.log' not in html


def test_css_block_nested_in_body():
    _, html, css, js = compile_src('div { p { Hi } css{ a { color: blue; } } }')
    assert 'a { color: blue; }' in css
    assert 'css' not in html or '<css' not in html


def test_spaced_css_is_element_not_block():
    _, html, css, js = compile_src('css { p { Hi } }')
    assert '<css>' in html
    assert '/* Author CSS */' not in css


def test_word_prefixed_css_not_block():
    # 'mycss{' must not be treated as an author block
    _, html, css, js = compile_src('mycss{ stuff }')
    assert '/* Author CSS */' not in css


# ---------- Variables, partials, directives, API opts, animations (1.2.0) ----------

def _compile_full(source: str, tmp_path=None):
    """compile_src + directive pipeline (vars/use) like the CLI does"""
    from htmlxify.utils.directives import resolve_uses, collect_vars, strip_directives
    pp = EscapeBlockPreprocessor()
    pre = pp.preprocess(source)
    ast = pp.restore_escape_content(ASTBuilder(pre, 'test').parse())
    ast = IndentationProcessor().process(ast)
    ast = resolve_uses(ast, tmp_path or __import__('pathlib').Path('.'))
    ast['vars'] = collect_vars(ast)
    ast = strip_directives(ast)
    html, _ = HTMLGenerator(ast, 'test').generate()
    css = CSSGenerator(ast).generate()
    js = JSGenerator(ast).generate()
    return ast, html, css, js


def test_set_var_interpolates_text():
    _, html, *_ = _compile_full('set(name: "World") p { Hello $name }')
    assert 'Hello World' in html
    assert '$name' not in html


def test_set_var_interpolates_attr_and_text():
    _, html, *_ = _compile_full('set(url: "x") a(href: "/$url", title: "${url}") { Go $url }')
    assert 'href="/x"' in html
    assert 'title="x"' in html
    assert 'Go x' in html


def test_unknown_var_stays_literal():
    _, html, *_ = _compile_full('p { price is $5 }')
    assert '$5' in html


def test_use_partial_inlines(tmp_path):
    (tmp_path / 'partials').mkdir()
    (tmp_path / 'partials' / 'nav.htmlxify').write_text(
        'nav { span { $site } }', encoding='utf-8')
    _, html, *_ = _compile_full(
        'set(site: "Acme") use(name: "nav")', tmp_path)
    assert '<nav>' in html and 'Acme' in html


def test_use_partial_missing_is_visible():
    _, html, *_ = _compile_full('use(name: "nope")')
    assert 'partial not found' in html


def test_if_each_emit_data_attrs_and_runtime():
    _, html, _, js = _compile_full(
        'div(if: "loggedIn") { Hi } li(each: "items") { $item }')
    assert 'data-if="loggedIn"' in html
    assert 'data-each="items"' in html
    assert '__applyEachDirectives' in js


def test_api_method_params_attrs():
    _, html, *_ = compile_src(
        'button(⚡-call: "getUser", method: "GET", params: "id=1") { Go }')
    assert 'data-api-method="GET"' in html
    assert 'data-api-params="id=1"' in html
    assert 'data-api-call="getUser"' in html


def test_animate_preset_3d():
    _, _, css, _ = compile_src('div(animate: "flip3d 2s") { X }')
    assert 'animation: flip3d 2s' in css
    assert 'transform-style: preserve-3d' in css
    assert '@keyframes flip3d' in css


def test_animate_builtin_no_duplicate_keyframes():
    _, _, css, _ = compile_src('div(animate: "spin") { X } div(animate: "spin") { Y }')
    assert css.count('@keyframes spin') == 1


def test_animate_attr_not_in_html():
    _, html, *_ = compile_src('div(animate: "fade") { X }')
    assert 'animate=' not in html


# ---------- Dynamic support: fetch:, form submit, reactive each ----------

def test_fetch_attrs_emit_data_attrs():
    _, html, *_ = compile_src(
        'div(fetch: "/todos", into: "todos", method: "GET", params: "limit=10") { Loading }')
    assert 'data-fetch="/todos"' in html
    assert 'data-into="todos"' in html
    assert 'data-api-method="GET"' in html
    assert 'data-api-params="limit=10"' in html


def test_fetch_generates_runtime_and_config():
    _, _, _, js = compile_src('div(fetch: "/todos") { X }')
    assert 'data-fetch' in js or '[data-fetch]' in js
    assert 'API_BASE_URL' in js          # config emitted even without ⚡-call
    assert 'dataUpdate' in js
    assert 'data-loaded' in js


def test_into_without_fetch_is_plain_attr():
    _, html, *_ = compile_src('div(into: "x") { X }')
    assert 'data-into' not in html


def test_form_api_call_submit_not_autofire():
    _, html, _, js = compile_src(
        'form { input(name: "email") button(⚡-call: "subscribe") { Go } }')
    assert 'data-api-call="subscribe"' in html
    assert "addEventListener('submit'" in js
    assert 'FormData' in js
    assert 'element.__payload' in js


def test_each_rerenders_on_dataupdate():
    _, _, _, js = compile_src('ul { li(each: "items") { $item } }')
    assert '__eachRegistry' in js
    assert '__rerenderEach' in js
    assert 'htmlxify-each-start' in js
    # dataUpdate listener must re-render each blocks, not just if:
    assert '__eachRegistry.forEach(__rerenderEach)' in js


def test_no_fetch_no_fetch_runtime():
    _, _, _, js = compile_src('p { Hello }')
    assert '[data-fetch]' not in js


# ---------- Gap fixes: refresh, nested each, hash routing ----------

def test_fetch_refresh_attr():
    _, html, _, js = compile_src('div(fetch: "/t", into: "t", refresh: "5") { X }')
    assert 'data-refresh="5"' in html
    assert 'setInterval' in js
    assert '__htmlxifyRefresh' in js


def test_refresh_without_fetch_is_plain_attr():
    _, html, *_ = compile_src('div(refresh: "5") { X }')
    assert 'data-refresh' not in html


def test_route_attrs_and_runtime():
    _, html, _, js = compile_src(
        'section(route: "/about") { A } section(route: "/") { H }')
    assert 'data-route="/about"' in html
    assert 'data-route="/"' in html
    assert '__applyRoutes' in js
    assert 'hashchange' in js


def test_nested_each_scoped_lookup():
    _, _, _, js = compile_src(
        'ul { li(each: "groups") { ul { li(each: "$item.items") { $item } } } }')
    assert '__renderNestedEach' in js
    assert '__insideEachTemplate' in js
    assert "key.charAt(0) === '$'" in js


def test_each_skips_detached_templates():
    _, _, _, js = compile_src('li(each: "items") { $item }')
    assert 'tpl.isConnected' in js


# ---------- Runtime smoke tests ----------

def test_generated_js_passes_node_check(tmp_path):
    """Every runtime feature combined must produce syntactically valid JS"""
    import shutil, subprocess
    node = shutil.which('node')
    if not node:
        pytest.skip('node not installed')
    _, _, _, js = compile_src('''
        html {
          body {
            div(fetch: "/todos", into: "todos", refresh: "5") { Loading }
            section(route: "/about") { A }
            ul { li(each: "groups") { h3 { $item.name } ul { li(each: "$item.items") { $item } } } }
            form { input(name: "e") button(⚡-call: "sub", into: "result") { Go } }
            p(if: "ok") { Yes }
          }
        }''')
    f = tmp_path / 'out.js'
    f.write_text(js, encoding='utf-8')
    r = subprocess.run([node, '--check', str(f)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_api_into_binding_attrs():
    _, html, *_ = compile_src('button(⚡-call: "getUsers", into: "users") { Load }')
    assert 'data-into="users"' in html
    _, _, _, js = compile_src('button(⚡-call: "getUsers", into: "users") { Load }')
    assert 'dataBindings[into]' in js
    assert 'dataUpdate' in js


def test_api_handler_loading_state():
    _, _, _, js = compile_src('button(⚡-call: "ping") { Go }')
    assert "setAttribute('data-loading', 'true')" in js
    assert 'removeAttribute' in js or "removeAttribute('data-loading')" in js
    assert 'finally' in js


def test_each_attr_interpolation_runtime():
    _, _, _, js = compile_src('a(each: "links") { x }')
    assert '__substitute' in js
    assert 'el.attributes' in js


# ---------- Compile-time logic (@if/@each) & prop objects (1.4.0) ----------

def _compile_file_source(source: str, tmp_path=None):
    """Full CLI-equivalent pipeline including server logic + directives."""
    from htmlxify.utils.server_logic import ServerLogicPreprocessor
    from htmlxify.utils.directives import resolve_uses, collect_vars, strip_directives
    pp = EscapeBlockPreprocessor()
    pre = pp.preprocess(source)
    pre = ServerLogicPreprocessor().preprocess(pre)
    ast = pp.restore_escape_content(ASTBuilder(pre, 'test').parse())
    ast = IndentationProcessor().process(ast)
    ast = resolve_uses(ast, tmp_path or Path('.'))
    ast['vars'] = collect_vars(ast)
    ast = strip_directives(ast)
    return ast


def test_compile_time_if_keeps_and_drops():
    ast = _compile_file_source('''
        set(n: 5)
        html { body {
          @if(n > 3) { p { Big } }
          @if(n < 3) { p { Small } }
          @unless(n > 10) { p { Not huge } }
        } }''')
    html, _ = HTMLGenerator(ast, 't').generate()
    assert 'Big' in html and 'Not huge' in html
    assert 'Small' not in html


def test_compile_time_each_expands():
    ast = _compile_file_source('''
        set(items: '["a", "b", "c"]')
        html { body { ul { @each(x: items) { li { $index:$x } } } } }''')
    html, _ = HTMLGenerator(ast, 't').generate()
    assert html.count('<li>') == 3
    assert '0:a' in html and '2:c' in html


def test_compile_time_each_dict_fields_and_range():
    ast = _compile_file_source('''
        set(users: '[{"name":"Al","role":"admin"}]')
        html { body {
          table { @each(u: users) { tr { td { $u.name } td { $u.role } } } }
          @each(i: range(2)) { p { n$i } }
        } }''')
    html, _ = HTMLGenerator(ast, 't').generate()
    assert 'Al' in html and 'admin' in html
    assert 'n0' in html and 'n1' in html


def test_compile_time_nested_each():
    ast = _compile_file_source('''
        set(depts: '[{"name":"Eng","members":["A","B"]}]')
        html { body { @each(d: depts) {
          h2 { $d.name }
          @each(m: d.members) { p { $d.name-$m } }
        } } }''')
    html, _ = HTMLGenerator(ast, 't').generate()
    assert 'Eng-A' in html and 'Eng-B' in html


def test_expr_functions_and_operators():
    ast = _compile_file_source('''
        set(name: "World", scores: '[1,2,3]', flag: true)
        html { body {
          @if(len(scores) == 3 and flag) { p { ok-$name } }
          @if(sum(scores) > 5 or name == "X") { p { sum-ok } }
        } }''')
    html, _ = HTMLGenerator(ast, 't').generate()
    assert 'ok-World' in html and 'sum-ok' in html


def test_dotted_var_interpolation():
    _, html, *_ = compile_src(
        'set() { } p { hi }')
    # dotted interpolation needs vars with dict values -> test via interpolate()
    from htmlxify.utils.directives import interpolate
    assert interpolate('Hello $user.name', {'user': {'name': 'Ann'}}) == 'Hello Ann'
    assert interpolate('$user.missing', {'user': {}}) == '$user.missing'
    assert interpolate('$plain', {'plain': 'x'}) == 'x'


def test_use_props_objects(tmp_path):
    from htmlxify.utils.directives import resolve_uses, collect_vars, strip_directives
    (tmp_path / 'partials').mkdir()
    (tmp_path / 'partials' / 'card.htmlxify').write_text(
        'div { h3 { $props.title } p { $props.body } span { $extra } }',
        encoding='utf-8')
    ast = ASTBuilder('body { use(name: "card", props: \'{"title":"T","body":"B"}\', extra: "E") }', 't').parse()
    ast = resolve_uses(ast, tmp_path)
    ast = strip_directives(ast)
    ast['vars'] = collect_vars(ast)
    html, _ = HTMLGenerator(ast, 't').generate()
    assert 'T' in html and 'B' in html and 'E' in html
    assert '$props' not in html


def test_use_same_partial_twice_scoped(tmp_path):
    from htmlxify.utils.directives import resolve_uses, collect_vars, strip_directives
    (tmp_path / 'partials').mkdir()
    (tmp_path / 'partials' / 'item.htmlxify').write_text('p { $label }', encoding='utf-8')
    ast = ASTBuilder(
        'body { use(name: "item", label: "first") use(name: "item", label: "second") }',
        't').parse()
    ast = resolve_uses(ast, tmp_path)
    ast = strip_directives(ast)
    ast['vars'] = collect_vars(ast)
    html, _ = HTMLGenerator(ast, 't').generate()
    assert 'first' in html and 'second' in html


# ---------- 1.4.1: comment stripping + theme opt-out ----------

def test_line_comments_stripped():
    from htmlxify.utils.server_logic import ServerLogicPreprocessor
    out = ServerLogicPreprocessor().preprocess('body {\n  // a comment\n  p { Hi }\n  // another\n}')
    assert '//' not in out
    assert 'p { Hi }' in out


def test_line_comment_midline_preserved():
    from htmlxify.utils.server_logic import ServerLogicPreprocessor
    out = ServerLogicPreprocessor().preprocess('p { see http://x.com }')
    assert 'http://x.com' in out


def test_theme_none_skips_default_theme():
    ast = _compile_file_source('html(theme: "none") { body { p { Hi } } }')
    css = CSSGenerator(ast).generate()
    assert '#0066cc' not in css and 'theme: none' in css


def test_theme_default_keeps_default_theme():
    ast = _compile_file_source('html { body { p { Hi } } }')
    css = CSSGenerator(ast).generate()
    assert '#0066cc' in css
