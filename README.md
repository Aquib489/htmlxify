# HTMLXIFY

**A compact brace syntax that compiles to HTML, with an agent skill. Token savings not yet benchmarked.**

HTMLXIFY is a markup language and compiler: you write `tag.class { content }` instead of HTML boilerplate, and it emits `<!DOCTYPE html>`, a stylesheet, and JS handlers. It ships with an agent skill (`Skill/`) so AI assistants can write and compile it correctly.

> **Honest status:** measured savings are real but modest — see [BENCHMARK.md](BENCHMARK.md). Against hand-minified HTML the source-size gap nearly disappears; the bigger win is that the compiler generates the CSS/JS boilerplate for you.
>
> **Try it in your browser:** [htmlxify playground](https://aquib489.github.io/htmlxify/) (compiles via Pyodide, nothing uploaded).

## 🌟 What is HTMLXIFY?

HTMLXIFY replaces verbose HTML boilerplate with a minimal brace syntax. You (or your AI agent) write less source; the compiler emits `<!DOCTYPE html>`, a responsive stylesheet, and JS handlers automatically.

### Before (Regular HTML):
```html
<!DOCTYPE html>
<html>
<head>
  <title>My Page</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <div id="app" class="container">
    <h1 class="title">Welcome</h1>
    <p class="subtitle">This is a paragraph</p>
    <button class="primary" onclick="trackClick()">Click Me</button>
  </div>
  <script src="app.js"></script>
</body>
</html>
```

### After (HTMLXIFY):

Write this in a file named `page.htmlxify`:

```markup
html {
  head {
    meta(charset: "UTF-8")
    meta(name: "viewport", content: "width=device-width, initial-scale=1.0")
    title { My Page }
    link(rel: "stylesheet", href: "page.css")
  }
  body {
    div#app.container {
      h1.title { Welcome }
      p.subtitle { This is a paragraph }
      button.primary(⚡-call: "trackClick") { Click Me }
    }
    script(src: "page.js") { }
  }
}
```

Then compile:
```bash
htmlxify page.htmlxify output/
```

**Result:** equivalent semantic HTML — with honest differences:
- `⚡-call: "trackClick"` becomes `data-api-call="trackClick"` + a generated JS handler, not `onclick`
- Boilerplate (doctype, html, head, meta tags) is generated automatically
- A responsive stylesheet and JS runtime are emitted alongside the HTML

On our 4 sample pages, source is ~28% smaller than typical agent-style HTML — see [BENCHMARK.md](BENCHMARK.md) for the real numbers and where HTML wins.

### Why HTMLXIFY? (The Token Angle)

Every character an agent generates costs tokens — and tokens cost money, latency, and context window. HTMLXIFY is designed around that:

- **Dramatically smaller source** — no `<!DOCTYPE>`, `<html>/<head>/<body>` wrappers, no closing-tag bookkeeping, no repeated attribute quoting.
- **Whitespace-faithful text** — `and/or`, `$5, ok?`, `(parens)` need no escaping, so generated prose stays compact *and* correct.
- **Deterministic, fast compiles** — single-pass Lark parser; `--quiet` mode prints nothing on success so agent builds stay cheap.
- **Small diffs** — edits touch a few characters of source instead of re-indenting nested HTML.
- **Built-in skill** — `Skill/` ships a single-file agent skill (`SKILL.md`, also zipped as `htmlxify-skill.zip`) so AI tools can write and compile HTMLXIFY correctly on the first try.

### Using the agent skill

The `Skill/` directory follows the standard agent-skill layout (`SKILL.md` + scripts) and works with Claude Code, Cursor, Codex, OpenCode, and other agents that support skill directories:

```bash
# Claude Code
cp -r Skill ~/.claude/skills/htmlxify

# Other agents: copy Skill/ into their skills directory
# (e.g. .agents/skills/htmlxify/ in the project, or the tool's global skills folder)
```

The skill's `description` frontmatter tells the agent when to load it; agents compile with `htmlxify page.htmlxify dist/ --quiet`, which emits all artifacts (`.html`, `.css`, `.js`, `.map`).

## ✨ Key Features

- ✅ **Compact Syntax** - brace/selector shorthand, ~28% less source than verbose HTML on benchmark pages (see [BENCHMARK.md](BENCHMARK.md))
- ✅ **Fast Compilation** - single-pass Lark parser, deterministic output, `--quiet` mode for scripts/agents
- ✅ **Agent-Ready Skill** - `Skill/` provides a single-file SKILL.md for AI assistants
- ✅ **No Configuration** - Works out of the box with sensible defaults
- ✅ **Auto-Generated CSS** - Comprehensive stylesheet automatically created
- ✅ **Author CSS/JS Blocks** - `css{...}`/`js{...}` raw blocks compile into the `.css`/`.js` outputs
- ✅ **Auto-Generated JS** - API handlers, data bindings, animation utilities
- ✅ **API Integration** - Built-in support for backend calls with `⚡-call` / `@-call`
- ✅ **Dynamic Data Binding** - Connect UI to data with `⚡-data` / `@-data`
- ✅ **Responsive Design** - Mobile-first CSS with breakpoints
- ✅ **Security** - HTML escaping plus `javascript:`/`vbscript:`/`data:` URL filtering in URL attributes
- ✅ **Void Elements** - Proper `<br>`, `<img>`, `<input>`, `<meta>`, etc. handling; bare `br`/`hr`/`img`/`input`/`wbr` work as elements
- ✅ **Escape Sequences** - `/{`, `/}`, `/(`, `/)` for literal braces/parens (parens are auto-handled in most text)
- ✅ **Escape Blocks** - Raw content with `escape{...}` preserving braces, parentheses
- ✅ **Boolean Attributes** - HTML5 booleans like `disabled`, `checked`, `required`
- ✅ **Language Server (experimental)** - LSP implementation in `language_server/` covering diagnostics, completion, hover, outline, formatting

## 📋 Implementation Status

| Feature | Status |
|---------|--------|
| **Parser** | ✅ Complete (73/73 tests passing) |
| **HTML Generator** | ✅ Complete (20+ KB output) |
| **CSS Generator** | ✅ Complete (7.3 KB with defaults) |
| **JavaScript Generator** | ✅ Complete (10.6 KB with API handlers) |
| **CLI Tool** | ✅ Complete & tested |
| **Standalone Executable** | ✅ Built for distribution (PyPI package) |
| **Backend Integration** | ✅ Complete (API calls with ⚡-call / @-call) |
| **Semantic Validator** | ✅ Complete |
| **Escape Blocks** | ✅ Complete (raw content with braces, parens) |
| **Language Server (LSP)** | ⚠️ Implemented, experimental (diagnostics, completion, hover, outline, formatting) |

## 🚀 Quick Start

### Installation

**Option 1: Install from PyPI (Recommended)**

```bash
pip install htmlxify
```

Then use the command:
```bash
htmlxify myfile.htmlxify output/
htmlxify hello.htmlxify output/ --verbose  # With verbose output
htmlxify --version                   # Check version
htmlxify --help                      # View help
```

**Option 2: Install from Source (For Development)**

```bash
# Installs the package plus language-server and dev/test dependencies
pip install -e ".[lsp,dev]"

# 3. Use the command
htmlxify myfile.htmlxify output/
```

**Option 3: Run Python CLI Directly**

```bash
# 1. Install the package (or just its runtime deps)
pip install -e .

# 2. Run the CLI
python -m htmlxify.cli myfile.htmlxify output/
python -m htmlxify.cli hello.htmlxify output/ --verbose  # With verbose output
```

### Your First HTMLXIFY File

Create a file named `hello.htmlxify`:

```markup
div#app.container {
  h1 { Hello World }
  p { Welcome to HTMLXIFY }
}
```

Compile it:

```bash
# Using installed package (recommended)
htmlxify hello.htmlxify output/

# Or using Python directly
python -m htmlxify.cli hello.htmlxify output/
```

This generates:
- `output/hello.html` - Clean, semantic HTML
- `output/hello.css` - Responsive stylesheet (when styles are used)
- `output/hello.js` - JavaScript handlers & utilities
- `output/hello.html.map` - Source map for debugging

Open `output/hello.html` in your browser and you're done! 🎉

**That's it!** No configuration, no build tools. Just HTML, CSS, and JS.

## 📖 Language Syntax Guide

### Basic Elements

```markup
// Single elements
div { Content }
p { Paragraph }
h1 { Heading }
button { Click Me }

// Void elements (no closing tag)
br
img(src: "photo.jpg", alt: "Photo")
input(type: "text")
meta(charset: "UTF-8")
```

### Classes & IDs

```markup
// Single class
div.container { ... }

// Multiple classes
button.primary.large { ... }

// IDs
div#main { ... }

// Classes and IDs together (any order works: #id.class or .class#id)
div.card#featured { ... }
```

### Attributes

```markup
// String attributes
button(onclick: "handleClick") { Click }
a(href: "https://example.com", target: "_blank") { Link }

// Boolean attributes (no value)
input(type: "checkbox", checked)
input(type: "text", disabled)
button(disabled) { Can't Click }
form(novalidate) { ... }
```

### Escape Sequences

Characters that conflict with syntax can be escaped manually — though most text needs no escaping at all: parentheses, commas, slashes, and punctuation are preserved as written.

```markup
// Escaped curly braces (still required for literal { } in text)
p { JSON: /{ "key": "value" /} }

// Parentheses work unescaped in text
p { Price: $99.99 (50% off) and formula: x^2 }

// If a paren group is glued to a word it parses as attributes;
// keep a space before it for literal text: 'word (text)' not 'word(text)'
```

### Escape Blocks

For larger blocks of raw content with special characters, use `escape{` (no space before the brace):

```markup
// Code with braces and parentheses
pre {
  escape{
    function greet() {
      console.log("Hello!");
    }
  }
}

// Preserves everything: {}, (), whitespace, special chars
article {
  h3 { Code Example }
  pre { escape{
    {}
    ()
    ⚡-call
    @-data
    #$%^&*()
    
    Blank lines preserved!
  } }
}
```

The `escape{...}` block:
- Preserves all special characters literally
- Maintains whitespace and blank lines
- Handles nested braces correctly
- Perfect for code snippets, formulas, JSON

### Author CSS & JS Blocks

Write real CSS and JavaScript directly — `css{...}` appends verbatim to the `.css` output, `js{...}` to the `.js` output (glued brace, like `escape{`):

```markup
css{
  .hero { background: linear-gradient(135deg, #667eea, #764ba2); }
  @media (max-width: 600px) { .hero { padding: 2rem 1rem; } }
}

js{
  document.querySelector('.hero').addEventListener('click', () => {
    console.log('clicked');
  });
}
```

`js{...}` code runs *after* the generated runtime, so it can use `apiHandlers`, `updateBinding()`, and `animationUtils`. For smaller styling needs, per-element `style:` and `animate:` attributes also compile into the stylesheet. Note: `css {` with a space is an element, not a block.

### Variables, Partials & Directives

**Variables** — `set()` defines `$vars`, interpolated in text and quoted attributes:

```markup
set(site: "Acme", year: 2026)
h1 { Welcome to $site }
a(href: "/$site/docs", title: "${site} docs") { Docs }
```

Unknown `$names` stay literal — that's what makes `each` item placeholders work. `set()` values auto-parse JSON, so lists/dicts/numbers/bools work in expressions, and dotted paths like `$user.name` resolve into nested objects.

**Compile-time logic** — `@if`/`@unless`/`@each` evaluate while compiling, so conditionals and loops produce plain markup with zero runtime cost:

```markup
set(plans: '[{"name":"Pro","price":19,"featured":true}]', count: 3)
@if(count > 2) { div.banner { Premium tier } }
@each(plan: plans) {
  div.card { h3 { $plan.name } p { $plan.price/mo } }
}
```

Expressions support arithmetic (`+ - * / // % **`), comparisons, `and`/`or`/`not`, `in`, subscripts (`items[0]`), paths (`user.name`), and functions (`len`, `range`, `sum`, `json`, `join`, `upper`, …). `$item`/`$item.field`/`$index` substitute per iteration and nesting works. `@if`/`@each` may appear inline but not inside quoted attribute values.

**Partials** — `use()` inlines a file from `partials/`, `_partials/`, `components/`, or the same directory:

```markup
use(name: "navbar", title: "Hi")   // -> partials/navbar.htmlxify
```

Extra attributes on `use` become `$vars` inside the partial — and are **scoped per call site**, so the same partial can be reused with different props safely. For object props use `props:` with a JSON string (single-quoted):

```markup
use(name: "card", props: '{"title":"GPU guide","rating":5,"tags":["cuda"]}')
// inside partial: $props.title, $title, $props.tags all work,
// and props feed the partial's own @if/@each compile-time directives
```

Partials can nest `use()` (depth-limited, cycle-safe) and contain `css{}`/`js{}` blocks.

**Client-side directives** — `if:`/`each:` compile to `data-*` attributes handled by the generated JS runtime:

```markup
div(if: "loggedIn") { Member area }
li(each: "todos") { $item.name — $index }
```

Data comes from `window.__HTMLXIFY_DATA`, `⚡-data` bindings, or `fetch:` sources (below). Inside `each`, `$item`, `$item.field`, and `$index` are substituted per row. Both directives re-render automatically when a `dataUpdate` event fires.

**Dynamic data** — `fetch:` loads a URL on page load and stores the result under `into:` (default: the path), feeding `each:`/`if:` automatically:

```markup
div(fetch: "/todos", into: "todos") { Loading... }
ul { li(each: "todos") { $item.name } }
```

Absolute `https://` URLs bypass `API_BASE_URL`; `method:`/`params:` work with `fetch:` too. The element gets `data-loaded`/`data-fetch-error` attributes so you can style loading/error states in `css{}`. Add `refresh: "5"` to poll every 5 seconds, or call `window.__htmlxifyRefresh()` from a `js{}` block for manual refreshes.

**Hash routing** — `route:` shows a section only when `location.hash` matches, giving you multi-view pages in a single file:

```markup
section(route: "/") { Home }
section(route: "/about") { About }
a(href: "#/about") { About }
```

**Nested `each:`** — inner loops resolve their key against the parent item, so tree data works. `$item`/`$index` interpolate in text *and* attribute values (`a(href: "/u/$item.id")`):

```markup
ul { li(each: "groups") { h3 { $item.name } ul { li(each: "$item.items") { $item } } } }
```

**API responses as data** — `into:` on a `⚡-call` stores the JSON response as a binding, so `each:`/`if:` can render it (same mechanism as `fetch:`). While any API call runs, the element is `disabled` and gets `data-loading="true"` for spinner styling:

```markup
button(⚡-call: "getUsers", into: "users") { Load }
ul { li(each: "users") { $item.name } }
```

**Forms** — a `⚡-call` element inside a `<form>` fires on submit (not page load) and sends all form fields as JSON:

```markup
form {
  input(name: "email", type: "email")
  button(⚡-call: "subscribe") { Subscribe }
}
```

**API options** — `⚡-call` accepts `method:` and `params:`:

```markup
button(⚡-call: "getUser", method: "GET", params: "id=42") { Load }
```

**Project mode** — point the CLI at a directory to compile every page at once (files/dirs named `partials`, `_partials`, `components`, or starting with `_` are skipped):

```bash
htmlxify src/ dist/
```

### Animation Presets

`animate: "name duration timing"` supports 12 built-in presets — 2D (`fade`, `slide`, `bounce`, `spin`, `float`, `pulse`, `shake`, `glow`) and 3D (`flip3d`, `rotate3d`, `cardflip`, `float3d`, which auto-get `transform-style: preserve-3d`). Custom names get a generic fade keyframes; override any preset with your own `@keyframes` inside a `css{}` block. Helper classes `.perspective` and `.preserve-3d` are included for multi-element 3D scenes.

### Nesting

```markup
div.container {
  h1 { Title }
  p { First paragraph }
  p { Second paragraph }
  button { Action }
}
```

### Text Content

```markup
// Simple text
p { This is a paragraph }

// Multiple lines of text (preserved)
p {
  This is a longer
  paragraph spanning
  multiple lines
}

// Mixed content (elements and text)
div {
  h1 { Title }
  This is text after heading
  p { Another element }
}
```

Text is whitespace-faithful: original spacing is preserved (`and/or`, `Hello, world`, `(parens)` render exactly as written), and bare void tags `br`, `hr`, `img`, `input`, `wbr` inside a body become elements (`p { br }` → `<p><br></p>`). Other bare words are text — write `link()` or `link {}` for elements.

## 🔥 Advanced Features

### Backend Integration

```markup
// Using ⚡ symbol
button(⚡-call: "selectPlan", data-plan: "starter") {
  Select Plan
}

// Using @ alias (same functionality)
button(@-call: "selectPlan", data-plan: "starter") {
  Select Plan
}
```

This generates:
- HTML: `<button data-api-call="selectPlan" data-plan="starter">`
- JS: Auto-triggers mock API handler with sample response

**Available endpoints with mock data:**
- `trackCTAClick` - CTA click tracking
- `submitForm` - Form submission handler
- `selectPlan` - Plan selection
- `contactSales` - Sales inquiry
- `getData` - Generic data retrieval

### Dynamic Data Binding

```markup
// Using ⚡ symbol
div(⚡-data: "userData") {
  p { User information }
}

// Using @ alias
div(@-data: "userData") {
  p { User information }
}
```

In JavaScript, update it dynamically:
```javascript
updateBinding('userData', 'new value');
```

### Semantic HTML

```markup
header.navbar {
  nav { Links }
}

main {
  article.post { Content }
}

footer { Copyright }
```

### Common Patterns

#### Navigation Bar
```markup
nav.navbar {
  div.brand { Logo }
  div.menu {
    a(href: "/") { Home }
    a(href: "/about") { About }
    a(href: "/contact") { Contact }
  }
}
```

#### Hero Section
```markup
div.hero {
  h1.hero-title { Welcome }
  p.hero-subtitle { Get started today }
  button.cta(⚡-call: "trackCTAClick") { Learn More }
}
```

#### Feature Grid
```markup
div.feature-grid {
  div.feature-card {
    h3 { Feature 1 }
    p { Description }
  }
  div.feature-card {
    h3 { Feature 2 }
    p { Description }
  }
  div.feature-card {
    h3 { Feature 3 }
    p { Description }
  }
}
```

#### Pricing Cards
```markup
div.pricing-grid {
  div.pricing-card {
    h3 { Starter }
    p.price { $9/month }
    button(⚡-call: "selectPlan", data-plan: "starter") { Choose }
  }
  div.pricing-card.featured {
    h3 { Pro }
    p.price { $29/month }
    button(⚡-call: "selectPlan", data-plan: "pro") { Choose }
  }
}
```

#### Comparison Table
```markup
table.comparison {
  thead {
    tr {
      th { Feature }
      th { Starter }
      th { Pro }
    }
  }
  tbody {
    tr {
      td { Users }
      td { Up to 10 }
      td { Unlimited }
    }
  }
}
```

## 💻 CLI Usage

### Basic Compilation

```bash
# Using installed package
htmlxify input.htmlxify output/
htmlxify input.htmlxify output/ --verbose
htmlxify input.htmlxify output/ --quiet   # silent on success (for scripts/agents)
htmlxify --version
htmlxify --help

# Or using Python directly
python -m htmlxify.cli input.htmlxify output/
```

### Output Files

For input file `mypage.htmlxify`, the compiler generates:

```
output/
├── mypage.html         # Semantic HTML structure
├── mypage.css          # Responsive stylesheet (7+ KB)
├── mypage.js           # JavaScript handlers & utilities
└── mypage.html.map     # Source map for debugging
```

## 📂 Project Structure

```
HTMLXIFY/
├── HTMLXIFY/                         # Main compiler package
│   ├── cli.py                     # Command-line interface
│   ├── parser/
│   │   ├── grammar.lark           # HTMLXIFY grammar
│   │   ├── ast_builder.py         # Parse tree to AST converter
│   │   └── indent_processor.py    # Indentation hierarchy
│   ├── generators/
│   │   ├── html_gen.py            # HTML output generator
│   │   ├── css_gen.py             # CSS output generator (650+ lines)
│   │   └── js_gen.py              # JavaScript output generator
│   ├── validator/
│   │   └── semantic.py            # Semantic validation
│   └── utils/
├── tests/
│   └── unit/test_parser.py        # 13 comprehensive tests
├── example.htmlx                  # Full feature demonstration
├── benchmarks/                     # Source-size benchmark (BENCHMARK.md)
├── language_server/               # Experimental LSP implementation
├── dist/
│   └── dist/                       # Built distributions (wheels/sdists)
├── build/
│   └── HTMLXIFY/                     # Build directory with dependencies
├── example_backend.py             # Example Flask backend
├── setup.py                       # Package configuration for PyPI
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## 🧪 Testing

The compiler includes comprehensive tests:

```bash
# Run all tests
pytest tests/unit/test_parser.py -v

# Run specific test
pytest tests/unit/test_parser.py::test_basic_element -v

# Run with coverage report
pytest tests/unit/ --cov=HTMLXIFY --cov-report=html
```

**Test Coverage:**
- Basic elements (div, p, button, etc.)
- Classes (single and multiple)
- IDs
- Attributes
- Special attributes (⚡-call, ⚡-data)
- Nesting and hierarchy
- Text content handling
- Mixed content (text + elements)
- Complex real-world structures

## 📊 Output Examples

### Generated HTML
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Page</title>
  <link rel="stylesheet" href="page.css">
</head>
<body>
  <div id="app" class="container">
    <h1 class="title">Hello World</h1>
    <p>Welcome to HTMLXIFY</p>
  </div>
  <script src="page.js"></script>
</body>
</html>
```

### Generated CSS (650+ lines of defaults)
```css
/* Reset & Base Styles */
* { margin: 0; padding: 0; box-sizing: border-box; }
html { font-size: 16px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto; }

/* Typography */
h1 { font-size: 2.5rem; font-weight: 600; }
h2 { font-size: 2rem; font-weight: 600; }

/* Responsive Design */
@media (max-width: 768px) {
  .feature-grid { grid-template-columns: 1fr; }
  body { font-size: 14px; }
}

/* And much more... */
```

### Generated JavaScript
```javascript
// Smart API URL Detection (4-level priority)
const API_BASE_URL = window.API_BASE_URL 
  || (function() {
    const meta = document.querySelector('meta[name="api-url"]');
    if (meta) return meta.getAttribute('content');
    if (window.location.hostname !== 'localhost') {
      return '/api';  // Same domain backend
    }
    return 'http://localhost:5000/api';  // Local development
  })();

// API Handlers (auto-wired to buttons with ⚡-call attribute)
const apiHandlers = {
  'trackCTAClick': async function(element) { ... },
  'selectPlan': async function(element) { ... },
  'submitForm': async function(element) { ... },
  // ... more handlers
};

// Data Bindings
const dataBindings = { ... };

// Animation Utilities
const animationUtils = { ... };
```

## 🎯 Real-World Examples

### Complete Landing Page

```markup
nav.navbar {
  div.brand { MyCompany }
  div.nav-links {
    a(href: "/") { Home }
    a(href: "/features") { Features }
    a(href: "/pricing") { Pricing }
  }
}

div.hero {
  h1 { Build Faster With HTMLXIFY }
  p { Compact syntax, measured savings — see BENCHMARK.md }
  button.cta(⚡-call: "trackCTAClick") { Get Started }
}

div.features {
  div.feature-grid {
    div.feature-card {
      h3 { Fast }
      p { Compiles in milliseconds }
    }
    div.feature-card {
      h3 { Simple }
      p { Intuitive syntax anyone can learn }
    }
    div.feature-card {
      h3 { Powerful }
      p { Generates clean semantic HTML }
    }
  }
}

footer.footer {
  p { Copyright 2025 }
}
```

## 🔒 Security

The compiler includes built-in safety features:

- **HTML escaping** for text content
- **URL scheme filtering**: `javascript:`/`vbscript:`/unsafe `data:` URLs are dropped from URL-bearing attributes (`href`, `src`, `action`, etc.)
- **JS string escaping** for generated handlers (`⚡-call`/`⚡-data` values are JSON-escaped)

Note: this is output hygiene, not a full XSS defense — sanitize untrusted data at your backend regardless.

## 🐛 Troubleshooting

### Issue: "File not found" error

```bash
# Make sure file has .htmlxify/.htmlx extension
htmlxify myfile.htmlxify output/

# Make sure output directory exists or will be created
htmlxify input.htmlxify ./dist/
```

### Issue: Classes or IDs not styling

Make sure you're using the correct syntax:
```markup
// Correct
div.my-class { ... }
div#my-id { ... }

// Wrong (won't work)
div .my-class { ... }
div #my-id { ... }
```

### Issue: Verbose mode not showing errors

Run with `--verbose` flag:
```bash
htmlxify input.htmlxify output/ --verbose
```

## 📚 Learning Resources

1. **Start Simple**: Try the Quick Start above
2. **Language Syntax**: Read the syntax guide section
3. **Advanced Features**: Explore ⚡-call and ⚡-data attributes
4. **Real Examples**: Check `example.htmlx` for a complete demo
5. **Test Suite**: Review `tests/unit/test_parser.py` for patterns

## 🚀 Distribution & Deployment

### Share the Package

The PyPI package installs the `htmlxify` command-line tool:

1. Users run `pip install htmlxify`
2. They can compile any `.htmlxify`/`.htmlx` file:
   ```bash
   htmlxify mysite.htmlxify output/
   ```
3. Requires Python 3.8+; `pip install htmlxify` pulls only the 3 runtime deps (lark, tinycss2, cssbeautifier)

### Deploy Generated Files

1. Compile your `.htmlxify` file to get HTML, CSS, JS
2. Configure API URL (3 simple ways):
   ```html
   <!-- Option 1: Meta tag -->
   <meta name="api-url" content="https://api.yourdomain.com">
   
   <!-- Option 2: Script variable -->
   <script>window.API_BASE_URL = 'https://api.yourdomain.com';</script>
   
   <!-- Option 3: Same domain (automatic) -->
   <!-- No configuration needed! Uses /api automatically -->
   ```
3. Upload HTML, CSS, JS to any web server
4. Done! Your site is live 🚀

## 🖥️ IDE Support (Language Server)

HTMLXIFY ships an **experimental Language Server Protocol (LSP)** implementation in `language_server/` that works with any LSP-capable editor:

### Implemented features

- Diagnostics from the real parser (with line numbers)
- Completion for tags, attributes, and snippets
- Hover documentation, document symbols/outline
- Document formatting
- Go-to-definition / find-references / rename for IDs and classes

> **Status: experimental.** It covers the core editing loop; expect rough edges. Bug reports welcome.

### VS Code Setup
```json
// .vscode/settings.json
{
  "htmlxify.languageServer.command": "htmlxify-lsp"
}
```

### Neovim Setup
```lua
-- init.lua
require('lspconfig').htmlxify.setup{
  cmd = { 'htmlxify-lsp' },
  filetypes = { 'htmlx', 'htmlxify' },
}
```

### Other IDEs
The language server works with Sublime Text, Emacs, JetBrains IDEs, Helix, and any editor supporting LSP.

See `language_server/README.md` for detailed setup instructions.

The language server requires the `lsp` extra:

```bash
pip install "htmlxify[lsp]"
```

### Running the Server
```bash
# After pip install "htmlxify[lsp]"
htmlxify-lsp

# Or directly
python -m language_server
```

## 🎯 Next Steps

After installing and creating your first file:

1. **Create a portfolio page** - Use feature cards and hero section
2. **Build a landing page** - Try navbar, hero, features, pricing, footer
3. **Make it dynamic** - Add ⚡-call endpoints for buttons
4. **Deploy to internet** - Upload files and configure API URL
5. **Share the compiler** - Others can `pip install htmlxify` and build their own sites

## 💡 Tips & Tricks

### Reusable Components

Create template files you can copy and modify:

```markup
// pricing-card.htmlxify
div.pricing-card {
  h3 { Plan Name }
  p.price { $X/month }
  ul {
    li { Feature 1 }
    li { Feature 2 }
  }
  button(⚡-call: "selectPlan") { Choose }
}
```

### Responsive Images

```markup
img(
  src: "image.jpg",
  alt: "Description",
  loading: "lazy"
)
```

### Form Patterns

```markup
form {
  input(type: "email", placeholder: "Email", required: true)
  input(type: "password", placeholder: "Password", required: true)
  button(type: "submit") { Sign In }
}
```

## 📄 License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0).
See the `LICENSE` file for the full license text and details.

## 🤝 Contributing

To contribute:
1. `pip install -e ".[lsp,dev]"` to get the package plus LSP and test dependencies
2. Create a feature branch
3. Write tests in `tests/unit/`
4. Submit a pull request

## 📞 Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the example.htmlx example
3. Check generated HTML/CSS/JS for clues

---

**Happy markup writing! 🎉**

Made with ❤️ for faster web development

---

**HTMLXIFY** - Because simpler markup means faster development. 🚀
