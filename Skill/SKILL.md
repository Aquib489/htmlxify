---
name: htmlxify
description: Write static HTML pages in htmlxify's compact brace syntax and compile them to HTML+CSS+JS. Use when the user asks to use htmlxify, save tokens building web pages, or create/edit .htmlxify files.
compatibility: Python 3.8+, htmlxify>=1.2.0
---

# htmlxify

Compact markup that compiles to a complete static site: `.html` + `.css` + `.js` + source map, with the asset tags already linked.

## Setup

```bash
pip install "htmlxify>=1.2.0"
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
- Compile-time logic: `@if(expr){...}` / `@unless(expr){...}` / `@each(item: expr){...}` evaluate at build time against `set()` vars — expressions support arithmetic, comparisons, `len()`, `range()`, lists/dicts, `$item.field`, `$index`, nesting. Not inside quoted attr values.
- Prop objects: `use(name: "x", props: '{"a":1,"list":[1,2]}')` — inside the partial use `$props.a`, `$a`, or `$props.list`; props also feed the partial's `@if`/`@each`. Same partial reusable with different props.
- Variables: `set(key: "value")` anywhere; interpolate with `$key`, `$key.field`, `"$key"`/`"${key}"` in quoted attrs. set() values auto-parse JSON (lists/dicts/numbers/bools). Unknown `$names` stay literal (needed for `each`).
- Partials: `use(name: "nav", title: "Hi")` inlines `partials/nav.htmlxify` (also `_partials/`, `components/`, or same dir). Extra attrs become variables inside the partial.
- Directives: `if: "key"` hides element when `window.__HTMLXIFY_DATA.key`/`dataBindings.key` is falsy; `each: "key"` repeats element per array item with `$item`, `$item.field`, `$index`. Both re-render on `dataUpdate`.
- Dynamic data: `div(fetch: "/todos", into: "todos")` GETs on load into `__HTMLXIFY_DATA`/bindings (absolute `https://` URLs bypass API_BASE_URL). `method:`/`params:` also work with `fetch:`; `refresh: "5"` polls every 5s; `window.__htmlxifyRefresh()` re-fetches manually from `js{}`.
- Routing: `section(route: "/about")` shows only at `#/about`; `route: "/"` is the default page. Link with `a(href: "#/about")`.
- Nested `each:`: inner `each: "$item.sub"` (or a field name on the parent item) loops over the parent item's array. `$item`/`$index` interpolate in text AND attribute values.
- API `into:`: `⚡-call: "ep", into: "key"` stores the JSON response as a binding so `each:`/`if:` can render it. Element gets `disabled`+`data-loading` while fetching.
- Forms: `⚡-call` inside a `form` fires on submit and sends all fields as JSON; outside a form it auto-fires on load.
- API calls: `button(⚡-call: "ep", method: "GET", params: "a=1")` — method defaults POST, params append to URL.
- Animations: `animate: "name duration timing"` — presets: fade, slide, bounce, spin, float, pulse, shake, glow, flip3d, rotate3d, cardflip, float3d. Custom names get a default fade keyframes; define your own via `css{ @keyframes ... }`.
- Per-element styling without blocks: `style: "prop: value"` and `animate: name` attributes.
- Project mode: `htmlxify src/ out/` compiles every page; files/dirs starting with `_` or named partials/, _partials/, components/ are skipped.
- Use plain HTML instead when the user needs an existing HTML codebase.
