"""
htmlxify benchmark — measures source size (chars) of .htmlxify files
vs hand-written equivalent .html files.

Token estimate uses the common ~4 chars/token heuristic for English/code.
This is a SOURCE-size comparison: it measures what an author (human or
agent) must generate, not compiler output.

Usage: python benchmarks/run_benchmark.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = Path(__file__).parent / 'pages'
sys.path.insert(0, str(ROOT))

CHARS_PER_TOKEN = 4  # rough heuristic, stated in output


def est_tokens(chars: int) -> int:
    return chars // CHARS_PER_TOKEN


def compile_outputs(hx_path: Path, tmp: Path):
    """Compile a page and return (html_chars, css_chars, js_chars)."""
    import subprocess, sys
    out = tmp / hx_path.stem
    out.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, '-m', 'htmlxify.cli', str(hx_path), str(out), '--quiet']
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    def size(ext):
        p = out / f'{hx_path.stem}{ext}'
        return len(p.read_text(encoding='utf-8')) if p.exists() else 0
    return size('.html'), size('.css'), size('.js')


def measure():
    import tempfile
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for hx in sorted(PAGES.glob('*.htmlxify')):
            html_file = hx.with_suffix('.html')
            hx_chars = len(hx.read_text(encoding='utf-8'))
            html_chars = len(html_file.read_text(encoding='utf-8')) if html_file.exists() else None
            compiled = compile_outputs(hx, Path(tmp))
            rows.append({
                'page': hx.stem,
                'hx': hx_chars,
                'html': html_chars,
                'out_html': compiled[0] if compiled else 0,
                'css': compiled[1] if compiled else 0,
                'js': compiled[2] if compiled else 0,
            })
    return rows


def main():
    skill = (ROOT / 'Skill' / 'SKILL.md').read_text(encoding='utf-8')
    rows = measure()

    lines = [
        '# htmlxify Benchmark',
        '',
        'Source-size comparison: characters an author must write for each page,',
        'htmlxify vs equivalent hand-written HTML. Tokens estimated at ~4 chars/token.',
        'Compiler output size is NOT counted — only what the author generates.',
        '',
        f'Agent instruction cost (SKILL.md, read once per session): '
        f'**{len(skill)} chars (~{est_tokens(len(skill))} tokens)**',
        '',
        '| Page | htmlxify src | HTML src | Savings | Free CSS+JS output |',
        '|------|-------------:|---------:|--------:|-------------------:|',
    ]

    total_hx = total_html = total_free = 0
    for r in rows:
        if r['html'] is None:
            continue
        total_hx += r['hx']
        total_html += r['html']
        free = r['css'] + r['js']
        total_free += free
        if r['html'] <= r['hx']:
            verdict = 'HTML wins'
        else:
            verdict = f"{round((1 - r['hx'] / r['html']) * 100)}% smaller"
        lines.append(
            f"| {r['page']} | {r['hx']} | {r['html']} | {verdict} | "
            f"{free} chars (~{est_tokens(free)} tok) |"
        )

    if total_html:
        overall = round((1 - total_hx / total_html) * 100)
        lines += [
            '',
            f'**Source: {total_hx} vs {total_html} chars — {overall}% less** '
            f'(~{est_tokens(total_html - total_hx)} tokens).',
            f'**Plus {total_free} chars (~{est_tokens(total_free)} tokens) of CSS+JS** '
            'the author never had to write.',
        ]

    lines += [
        '',
        '## Methodology & caveats',
        '',
        '- HTML baselines are typical agent-style output (indented, full',
        '  boilerplate). Against *hand-minified* HTML the gap nearly',
        '  disappears — htmlxify wins on convenience and auto-CSS/JS,',
        '  not on raw character count for tiny pages.',
        '- The "free CSS+JS" column counts generated boilerplate per page;',
        '  most of it is identical across pages (default theme + runtime).',
        '  An agent building HTML would not necessarily write equivalent',
        '  CSS/JS unless asked — so treat this as an upper bound.',
        '- Prose-heavy pages (article.htmlxify) show the smallest gains; markup-',
        '  heavy pages (landing, form) gain the most.',
        '- SKILL.md (~1.4 KB) is a one-time per-session cost for agents.',
        '- Char counts are a proxy for tokens; measure with a real tokenizer',
        '  before quoting precise token numbers.',
    ]

    out = ROOT / 'BENCHMARK.md'
    out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
