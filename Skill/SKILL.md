---
name: htmlxify
description: Write static HTML pages in htmlxify's compact brace syntax and compile them to HTML+CSS+JS. Use when the user asks to use htmlxify, save tokens building web pages, or create/edit .htmlxify files.
compatibility: Python 3.8+, htmlxify>=1.0.9
---

# htmlxify

Install once: `pip install "htmlxify>=1.0.9"`

Install this skill: copy this directory into your agent's skills folder —
Claude Code: `~/.claude/skills/htmlxify/`, Cursor/Codex/OpenCode:
their respective skills directories (or `.agents/skills/` where supported).

Write `page.htmlxify`, then run `python scripts/build.py page.htmlxify dist/`.
If it fails, fix the reported line and rebuild. Never claim success without a passing build.
Add `--verbose` only when you need the compiler's step-by-step output.

## Syntax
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

## Rules
- Selectors: `tag.class#id` — classes and id in any order, both repeatable.
- Text keeps its exact spacing: `and/or`, `cost is $5, ok?`, `(parens)` need no escaping.
- `word(...)` glued to a word = attributes; `word (...)` spaced = literal text.
- Void tags `br`, `hr`, `img`, `input`, `wbr` work bare: `p { br }` -> `<br>`.
- Other bare words inside `{}` are text — write `link()` or `link {}` for elements.
- Raw code samples: `pre { escape{ ... } }` — no space before `{`.
- `escape` is a reserved keyword; avoid it as plain text before a `{`.
- `javascript:`/`vbscript:`/`data:` URLs in href/src are dropped by the compiler.
- Use plain HTML instead when the user needs an existing HTML codebase.
