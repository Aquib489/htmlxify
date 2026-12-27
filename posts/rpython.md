# r/Python draft

**Title:** I built a compact markup language that compiles to HTML/CSS/JS — measured the source-size savings honestly

**Body:**

I kept seeing claims that DSLs "save 70% tokens" for LLM-generated HTML. I wanted real numbers, so I built htmlxify (https://github.com/Aquib489/htmlxify) — a brace-syntax markup language with a Lark parser that emits HTML + CSS + JS — and benchmarked it properly.

Headline findings (details + reproducible script in the repo's BENCHMARK.md — these are character counts, not token counts):

- **~28% less source** than verbose, agent-style HTML across 4 sample pages (landing, form, invoice, article)
- **Near-wash vs hand-minified HTML** — about 6% on the README example without whitespace; not benchmarked across pages
- Prose-heavy pages gain the least; markup-heavy pages gain the most
- The compiler also emits ~7KB of CSS boilerplate per page that the author never writes (the JS output is only ~21 bytes unless you use the `⚡-call`/`⚡-data` attributes, then ~4KB) — I count this separately since an agent wouldn't necessarily generate equivalent CSS unless asked

Technical bits if you're curious:
- Pure Python, single-pass Lark grammar, 73 unit tests
- `pip install htmlxify` → `htmlxify page.htmlxify out/` (also `--quiet` for scripting)
- Includes an experimental LSP and an agent skill directory
- There's a browser playground (Pyodide): https://aquib489.github.io/htmlxify/

Known weaknesses, filed as issues: `install_requires` includes dev deps that break Pyodide installs (#2).

Would love feedback on the benchmark methodology — is char-count/4 a reasonable token proxy, or should I wire up a real tokenizer (tiktoken) for the next revision?
