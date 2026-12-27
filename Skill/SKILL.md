---
name: htmlxify
description: Write static HTML pages in htmlxify's compact brace syntax and compile them to HTML+CSS+JS. Use when the user asks to use htmlxify, save tokens building web pages, or create/edit .htmlxify files.
compatibility: Python 3.8+, htmlxify>=1.1.0
---

# htmlxify

Compact markup that compiles to a complete static site: `.html` + `.css` + `.js` + source map, with the asset tags already linked.

## Setup

```bash
pip install "htmlxify>=1.1.0"
```

## Build loop

1. Write the page as `page.htmlxify`.
2. Compile: `htmlxify page.htmlxify dist/` (`--quiet` prints nothing on success — prefer it in scripts).
3. If it fails, fix the reported line and rebuild. Never claim success without a passing build.
4. `--verbose` only when you need the compiler's step-by-step output.

Output: `dist/page.html`, `dist/page.css`, `dist/page.js`, `dist/page.html.map`.

## Syntax

```markup
html {
  head { title { My page } }
  body {
    div.card#main {
      h1 { Title }
      a(href: "/about") { About }
      input(type: "text", disabled)
    }
  }
}
```

## Rules

- Selectors: `tag.class#id` — classes and id in any order, both repeatable.
- Text keeps its exact spacing: `and/or`, `cost is $5, ok?`, `(parens)` need no escaping.
- `word(...)` glued to a word = attributes; `word (...)` spaced = literal text.
- Void tags `br`, `hr`, `img`, `input`, `wbr` work bare: `p { br }` -> `<br>`.
- Other bare words inside `{}` are text — write `link()` or `link {}` for elements.
- Raw code samples: `pre { escape{ ... } }` — no space before `{`.
- `escape` is a reserved keyword; avoid it as plain text before a `{`.
- `javascript:`/`vbscript:`/`data:` URLs in href/src are dropped by the compiler.
- Author blocks (glued brace, raw content): `css{ ... }` appends to the `.css` file, `js{ ... }` appends to the `.js` file. `css {` with a space is an element, not a block.
- Per-element styling without blocks: `style: "prop: value"` and `animate: name` attributes.
- Use plain HTML instead when the user needs an existing HTML codebase.
