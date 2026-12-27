# Show HN draft

**Title:** Show HN: HTMLXIFY – a compact brace syntax that compiles to HTML, with an agent skill

**Body:**

I got tired of HTML boilerplate — especially when an AI agent is writing it and every `<div>` costs tokens. So I built htmlxify: a small Python compiler where you write

```
html {
  head { title { Hello } }
  body {
    div#app.container {
      h1.title { Welcome }
      button.primary(⚡-call: "trackCTAClick") { Click me }
    }
  }
}
```

and get `index.html` + `index.css` + `index.js` out.

What it actually does (v1.3.x — it grew into a small templating language, not just markup shorthand):
- Variables (`set(site: "Acme")` + `$site`), partials (`use(name: "nav")` from `partials/` dirs), project mode (`htmlxify src/ out/`)
- Author `css{...}`/`js{...}` blocks for real stylesheets and scripts
- Client-side directives: `if:`/`each:` (reactive, nested loops supported), `fetch:` data sources with polling, `route:` hash routing for multi-view pages
- Forms: `⚡-call` inside a `<form>` submits fields as JSON; API calls support `method:`/`params:`/`into:`
- 12 animation presets incl. 3D (`flip3d`, `rotate3d`, `cardflip`, `float3d`)
- Single-pass Lark parser, deterministic output, `pip install htmlxify` → `htmlxify file.htmlxify out/`
- Auto-generates doctype/head boilerplate, a ~7KB responsive stylesheet, and a JS runtime (tiny — ~21 bytes — unless you use the dynamic features)
- Ships an agent skill (`Skill/SKILL.md`) so coding assistants can write and compile it correctly
- Whitespace-faithful text: `and/or`, `(parens)`, `$5` need no escaping
- Experimental LSP for VS Code/Neovim/etc.

What I measured (honest numbers, full methodology in BENCHMARK.md — these are source *character* counts, not token counts):
- On 4 sample pages, source is ~28% smaller than *verbose agent-style* HTML
- Against hand-minified HTML the gap nearly disappears — about 6% on the README example without whitespace; not benchmarked across pages
- Prose-heavy pages gain the least; markup-heavy pages gain the most
- The compiler also emits ~7KB of CSS boilerplate per page that the author never writes (JS is only ~21 bytes unless you use the API-binding attributes). Whether that's "free tokens" depends on whether you'd have written equivalent CSS anyway.
- Char counts are a proxy; I haven't run a real tokenizer benchmark yet.

What's weak / known issues:
- Savings shrink a lot on prose-heavy pages
- LSP is experimental

Playground (compiles in-browser via Pyodide): https://aquib489.github.io/htmlxify/
Repo: https://github.com/Aquib489/htmlxify — GPL-3.0, 105 tests passing, v1.3.1 on PyPI.

Happy to answer questions about the grammar or the benchmark methodology.
