# dev.to draft

**Title:** I built a markup language to cut LLM token costs — then measured whether it actually works

**Body:**

Every time an AI agent writes a web page, it pays for `<!DOCTYPE html>`, `<html>`, `<head>`, repeated closing tags, and boilerplate attributes — all in output tokens. I built **htmlxify**, a compact brace syntax that compiles to HTML/CSS/JS, specifically to reduce that cost. Then I benchmarked it instead of guessing.

## The syntax

```markup
html {
  head { title { Acme — Analytics } }
  body {
    div#app.container {
      h1.title { Welcome }
      p.subtitle { Privacy-first analytics }
      button.primary(⚡-call: "trackCTAClick") { Start free }
    }
  }
}
```

`htmlxify page.htmlxify out/` produces `page.html`, `page.css`, `page.js`. `pip install htmlxify`, Python 3.8+, 73 tests.

## What the benchmark actually showed

I wrote 4 sample pages (landing, form, invoice, article) in both htmlxify and equivalent HTML, and measured source characters — what the *author* must generate, not compiler output:

| Page | htmlxify | HTML (agent-style) | Savings |
|------|---------:|-------------------:|--------:|
| article | 783 | 947 | 17% |
| form | 612 | 939 | 35% |
| invoice | 579 | 832 | 30% |
| landing | 780 | 1,121 | 30% |

**~28% less source overall** — but honest caveats:

- Against *hand-minified* HTML the gap nearly disappears (~6% on the original README example). If your baseline is already tight HTML, htmlxify isn't a token win.
- Prose-heavy content (articles) benefits least.
- The compiler also emits ~17KB of CSS/JS boilerplate the author never writes — real token savings *if* you'd otherwise generate equivalent assets.
- I used chars/4 as a token proxy; a real tiktoken benchmark is on the roadmap.

## Try it

- Playground (runs in-browser via Pyodide): https://aquib489.github.io/htmlxify/
- Repo: https://github.com/Aquib489/htmlxify — benchmark script is in `benchmarks/`, methodology in `BENCHMARK.md`

## What's still weak

Generated HTML doesn't yet `<link>` its own CSS/JS (filed as issue #1), `install_requires` is heavier than it should be (#2), and the LSP is experimental. v1.0.7 is on PyPI.

If you've benchmarked DSL-vs-HTML token costs yourself, I'd love to compare methodologies — the char-count proxy is the weakest part of mine.
