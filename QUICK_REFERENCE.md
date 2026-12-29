# htmlxify Quick Reference

Compact brace syntax that compiles to `.html` + `.css` + `.js`. ~28% less source than verbose HTML on benchmark pages (see BENCHMARK.md).

## Element Syntax

```
element(.class)* (#id)? (attr: value)* { content }
// selectors in any order: div#id.class works too
```

## Text Rules
```
p { and/or, $5, (parens) }        // punctuation preserved as written
p { br }                          // bare void tags -> <br>, <hr>, <img>, <input>, <wbr>
p { link }                        // other bare words -> text (use link() or link {})
pre { escape{ ... } }             // raw block, no space before {
a(href: "javascript:x") { }      // dangerous URLs are dropped automatically
```

### Bare void tags inside a body

An unadorned word inside `{ ... }` is normally literal text. Exactly five
void tags are exceptions: `br`, `hr`, `img`, `input`, and `wbr`. For example,
`p { br }` emits a line break, while `p { link }` contains the word `link`,
not a link element. Other void tags (including `source`, `track`, `area`,
`base`, and `param`) also stay text when written bare inside a body.

Use explicit empty parentheses or attributes when you mean one of those tags:

```markup
head { link(rel: "stylesheet", href: "main.css") }
video { source(src: "clip.mp4", type: "video/mp4") }
p { escape{ br } }               // literal word br
```

`link()` and `source()` also explicitly identify elements. This is a syntax
rule, not a change to the set of HTML void elements. The whitelist avoids
turning ordinary English words into element nodes unexpectedly.

## Cheat Sheet

### Basic Elements
```markup
div { ... }
p { ... }
h1, h2, h3, h4, h5, h6 { ... }
button { ... }
a(href: "url") { ... }
img(src: "url", alt: "text")
input(type: "text")
```

### Classes & IDs
```markup
div.classname { ... }
div.class1.class2 { ... }
div#idname { ... }
div#id.classname { ... }
```

### Attributes
```markup
// Multiple attributes
a(
  href: "url",
  target: "_blank",
  class: "link"
) { ... }

// Common attributes
(type: "email")
(placeholder: "text")
(required: true)
(disabled: false)
(data-id: "123")
```

### Special Attributes
```markup
// Backend call
button(⚡-call: "endpoint") { ... }

// Dynamic data
div(⚡-data: "dataKey") { ... }

// Inline style / animation (compiled into .css)
div.card(style: "color: red; padding: 1rem") { ... }
div.card(animate: "fade") { ... }
```

### Author Blocks (raw CSS/JS, glued brace)
```markup
css{
  .card { border: 2px solid blue; }
  @media (max-width: 600px) { .card { padding: 4px; } }
}
js{
  console.log('page loaded');
}
// -> appended verbatim to page.css / page.js.
// 'css {' with a space is an element, NOT a block.
```

### Variables & Partials
```markup
set(site: "Acme", year: 2026)
p { Welcome to $site ($year) }        // -> Welcome to Acme (2026)
a(href: "/$site") { link }            // interpolated in quoted attrs too

use(name: "nav", title: "Hi")         // inlines partials/nav.htmlxify
// partials/ _partials/ components/ dirs are searched, then same dir.
// use attrs become $vars inside the partial.
```

### Compile-Time Logic (server-side, evaluated at build)
```markup
set(count: 3, plans: '[{"name":"Pro","price":19}]', flag: true)
@if(count > 2) { p { Big tier } }        // kept or dropped at compile time
@unless(flag) { p { Hidden } }
@each(plan: plans) {                     // expands to N copies at compile time
  div.card { h3 { $plan.name } p { $$plan.price/mo } }
}
// Expressions: + - * / // % **, == != < <= > >=, and/or/not, in,
// subscripts a[0], paths a.b, calls: len str int float round min max
// sum abs range sorted any all join upper lower trim json
// $item / $item.field / $index inside @each; nesting works.
// NOTE: @if/@each may appear inline but NOT inside quoted attr values.
```

### Component Prop Objects
```markup
use(name: "card", props: '{"title":"Hi","tags":["a","b"],"featured":true}')
// Inside the partial: $props.title, $title (flattened), $props.tags
// props also seed @if/@each inside the partial. Reusing the same
// partial with different props is safe — vars are scoped per call site.
```

### Directives (client-side, need JS runtime)
```markup
div(if: "loggedIn") { Member area }    // hidden unless data says truthy
li(each: "todos") { $item.name — $index }  // repeats per array item
// Data source: window.__HTMLXIFY_DATA = { loggedIn: true, todos: [...] }
// or ⚡-data bindings. $item / $item.field / $index inside each.
// each:/if: re-render automatically when data changes (dataUpdate event).
```

### Dynamic Data & Forms
```markup
div(fetch: "/todos", into: "todos") { Loading... }
// GETs API_BASE_URL + "/todos" on load, stores JSON under "todos",
// then each:/if: re-render. method:/params: also work with fetch:.
// Absolute URLs (https://...) bypass API_BASE_URL.
// refresh: "5" re-fetches every 5s; js{} can call window.__htmlxifyRefresh().

section(route: "/about") { About }   // hash routing: shown only at #/about
// route: "/" matches the empty hash. Nav links: a(href: "#/about").

ul {                                // nested each: inner key resolves
  li(each: "groups") {              // against the parent $item
    h3 { $item.name }
    ul { li(each: "$item.items") { $item } }
  }
}
// $item/$index also interpolate inside attribute values:
// a(each: "links", href: "/u/$item.id") { $item.name }
// While a ⚡-call runs, the element gets disabled + data-loading="true".

form {
  input(name: "email")
  button(⚡-call: "subscribe") { Subscribe }
}
// ⚡-call inside a form fires on SUBMIT (not page load) and sends all
// form fields as JSON. Outside a form it still auto-fires on load.
```

### API Call Options
```markup
button(⚡-call: "getUser", method: "GET", params: "id=42") { Load }
// method: GET|POST|... (default POST), params appended to URL query.
```

### Animation Presets
```
fade slide bounce spin float pulse shake glow          (2D)
flip3d rotate3d cardflip float3d                        (3D, preserve-3d auto)
animate: "name duration timing"  e.g. animate: "flip3d 3s ease-in-out"
custom names -> generic fade keyframes; override via css{ @keyframes x {...} }
helpers: .perspective .preserve-3d classes
```

### Nesting
```markup
div {
  h1 { Title }
  p { Content }
  button { Action }
}
```

### Available Classes
```
.navbar          .hero           .container
.feature-card    .feature-grid   .pricing-card
.pricing-grid    .badge          .comparison
.footer          .button         .primary
```

### Available Endpoints
```
trackCTAClick    submitForm      selectPlan
contactSales     getData         getStats
```

## Common Patterns

### Navigation
```markup
nav.navbar {
  div.brand { Logo }
  div.menu {
    a(href: "/") { Home }
    a(href: "/about") { About }
  }
}
```

### Hero Section
```markup
div.hero {
  h1 { Title }
  p { Subtitle }
  button(⚡-call: "trackCTAClick") { CTA }
}
```

### Feature Cards
```markup
div.feature-grid {
  div.feature-card { Feature 1 }
  div.feature-card { Feature 2 }
  div.feature-card { Feature 3 }
}
```

### Pricing Cards
```markup
div.pricing-grid {
  div.pricing-card {
    h3 { Plan }
    button(⚡-call: "selectPlan") { Choose }
  }
  div.pricing-card.featured {
    h3 { Best }
    button(⚡-call: "selectPlan") { Choose }
  }
}
```

### Form
```markup
form {
  input(type: "text", placeholder: "Name")
  input(type: "email", placeholder: "Email")
  textarea(placeholder: "Message")
  button(type: "submit") { Send }
}
```

### Table
```markup
table.comparison {
  thead {
    tr {
      th { Column }
      th { Value }
    }
  }
  tbody {
    tr {
      td { Data }
      td { Value }
    }
  }
}
```

### Lists
```markup
ul {
  li { Item 1 }
  li { Item 2 }
  li { Item 3 }
}
```

### Footer
```markup
footer.footer {
  div.footer-column { Section 1 }
  div.footer-column { Section 2 }
  div.copyright { Copyright }
}
```

## CLI Commands

```bash
# Compile
htmlxify input.htmlxify output/

# Verbose
htmlxify input.htmlxify output/ --verbose

# Help
htmlxify --help

# Version
htmlxify --version
```

## Semantic HTML Elements

```
header    footer    main
nav       article   section
aside     figure    details
summary   dialog    form
```

## Tips

- ✓ Use `.class-name` format for classes
- ✓ Use `#unique-id` for IDs (one per element)
- ✓ Attributes: `(key: value, key2: value2)`
- ✓ No spaces before `.` or `#`
- ✓ Use descriptive class names
- ✓ Close all braces `{ }`

## Common Mistakes

```markup
// ❌ WRONG - space before dot
div .container { ... }

// ✓ CORRECT
div.container { ... }

// ❌ WRONG - space before hash
div #main { ... }

// ✓ CORRECT
div#main { ... }

// ❌ WRONG - no comma between attributes
button(onclick: "x" data-id: "1") { }

// ✓ CORRECT
button(onclick: "x", data-id: "1") { }

// ❌ WRONG - unquoted string
a(href: example.com) { }

// ✓ CORRECT
a(href: "example.com") { }
```

## File Structure

```
Input:   mypage.htmlxify
         └─→ Compiler
         ├─→ mypage.html (HTML)
         ├─→ mypage.css (Styles)
         ├─→ mypage.js (JavaScript)
         └─→ mypage.html.map (Source Map)
```

## Output File Sizes

- HTML: ~10-15 KB (semantic structure)
- CSS: ~7+ KB (650+ lines of defaults + custom)
- JS: ~5 KB (API handlers, data binding, animations)

## Getting Help

1. Read [README.md](README.md) for overview
2. Check [HOW_TO_USE.md](HOW_TO_USE.md) for detailed guide
3. Review `comprehensive_test.htmlxify` for examples
4. Check generated files for clues
5. Use `--verbose` flag for debugging

---

**Quick tip:** Copy and paste the patterns above to start building pages immediately!
