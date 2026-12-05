# HTMLXIFY Language Server

A **professional-grade Language Server Protocol (LSP)** implementation for HTMLXIFY that works with **any IDE** supporting LSP.

## ✨ Features (18+ LSP Capabilities)

### Core Features
| Feature | Description |
|---------|-------------|
| 🔴 **Real-time Diagnostics** | Instant syntax and semantic error reporting via HTMLXIFY parser |
| 📝 **Code Completion** | 100+ HTML tags, attributes, escape blocks, and snippets |
| 💡 **Hover Information** | Documentation for tags, @-call/@-data, and escape blocks |
| 🗂️ **Document Symbols** | Outline view with tags, IDs, and classes hierarchy |
| 🎨 **Document Formatting** | Smart auto-indent based on brace structure |

### Navigation Features
| Feature | Description |
|---------|-------------|
| 🔗 **Go-to-Definition** | Jump to ID/class definitions (Ctrl+Click) |
| 🔍 **Find References** | Locate all usages of an ID or class |
| 🌐 **Workspace Symbols** | Search symbols across all open files (Ctrl+T) |

### Editing Features
| Feature | Description |
|---------|-------------|
| ✏️ **Rename Support** | Rename IDs/classes across the document (F2) |
| 🔧 **Code Actions** | Quick fixes for void elements, missing braces |
| 📋 **Signature Help** | Attribute hints while typing in parentheses |
| 🖍️ **Document Highlight** | Highlight all occurrences of a symbol |

### Code Intelligence
| Feature | Description |
|---------|-------------|
| 📁 **Folding Ranges** | Collapse/expand code blocks |
| ⬜ **Selection Range** | Smart expand/shrink selection |
| 🔗 **Document Links** | Clickable URLs detected in code |

## 🚀 Installation

### From PyPI (when published)
```bash
pip install htmlxify
```

### From Source
```bash
cd htmlxify
pip install -e .
```

## 🖥️ IDE Integration

### VS Code

1. Install the HTMLXIFY extension (coming soon) OR
2. Use a generic LSP client extension and configure it:

Create `.vscode/settings.json`:
```json
{
  "htmlxify.languageServer.enabled": true,
  "htmlxify.languageServer.path": "htmlxify-lsp"
}
```

Or with a generic LSP extension like `vscode-langservers`:
```json
{
  "lsp.server.htmlxify": {
    "command": "htmlxify-lsp",
    "filetypes": ["htmlx", "htmlxify"]
  }
}
```

### Neovim (with nvim-lspconfig)

Add to your `init.lua`:
```lua
local lspconfig = require('lspconfig')
local configs = require('lspconfig.configs')

-- Register HTMLXIFY language server
if not configs.htmlxify then
  configs.htmlxify = {
    default_config = {
      cmd = { 'htmlxify-lsp' },
      filetypes = { 'htmlx', 'htmlxify' },
      root_dir = lspconfig.util.root_pattern('.git', 'package.json'),
      settings = {},
    },
  }
end

lspconfig.htmlxify.setup{}
```

Also add filetype detection in `~/.config/nvim/filetype.lua`:
```lua
vim.filetype.add({
  extension = {
    htmlx = 'htmlx',
    htmlxify = 'htmlxify',
  },
})
```

### Sublime Text (with LSP package)

1. Install the [LSP](https://packagecontrol.io/packages/LSP) package
2. Open `Preferences > Package Settings > LSP > Settings`
3. Add:

```json
{
  "clients": {
    "htmlxify": {
      "enabled": true,
      "command": ["htmlxify-lsp"],
      "selector": "source.htmlx, source.htmlxify"
    }
  }
}
```

### Emacs (with lsp-mode)

Add to your Emacs config:
```elisp
(use-package lsp-mode
  :hook ((htmlx-mode . lsp))
  :commands lsp)

(with-eval-after-load 'lsp-mode
  (add-to-list 'lsp-language-id-configuration '(htmlx-mode . "htmlxify"))
  
  (lsp-register-client
   (make-lsp-client
    :new-connection (lsp-stdio-connection '("htmlxify-lsp"))
    :activation-fn (lsp-activate-on "htmlxify")
    :server-id 'htmlxify-lsp)))
```

### JetBrains IDEs (IntelliJ, WebStorm, PyCharm)

1. Install the [LSP Support](https://plugins.jetbrains.com/plugin/12656-lsp-support) plugin
2. Go to `Settings > Languages & Frameworks > Language Server Protocol`
3. Add a new server:
   - **Name**: HTMLXIFY
   - **Command**: `htmlxify-lsp`
   - **File patterns**: `*.htmlx;*.htmlxify`

### Helix

Add to `~/.config/helix/languages.toml`:
```toml
[[language]]
name = "htmlxify"
scope = "source.htmlx"
file-types = ["htmlx", "htmlxify"]
roots = []
language-server = { command = "htmlxify-lsp" }
```

### Zed

Add to your Zed settings:
```json
{
  "lsp": {
    "htmlxify": {
      "command": "htmlxify-lsp"
    }
  },
  "file_types": {
    "HTMLXIFY": ["htmlx", "htmlxify"]
  }
}
```

## 🔧 Running the Server Manually

```bash
# After pip install
htmlxify-lsp

# Or directly with Python
python -m language_server
```

## 📡 Protocol Support

The HTMLXIFY Language Server implements **LSP 3.17** and supports 18+ features:

| Method | Support | Description |
|--------|---------|-------------|
| `textDocument/didOpen` | ✅ | Track opened documents |
| `textDocument/didChange` | ✅ | Real-time updates |
| `textDocument/didSave` | ✅ | Save event handling |
| `textDocument/completion` | ✅ | Code completion |
| `textDocument/hover` | ✅ | Hover documentation |
| `textDocument/documentSymbol` | ✅ | Document outline |
| `textDocument/formatting` | ✅ | Auto-format |
| `textDocument/publishDiagnostics` | ✅ | Error reporting |
| `textDocument/definition` | ✅ | Go-to-definition |
| `textDocument/references` | ✅ | Find all references |
| `textDocument/rename` | ✅ | Rename symbols |
| `textDocument/prepareRename` | ✅ | Rename validation |
| `textDocument/codeAction` | ✅ | Quick fixes |
| `textDocument/signatureHelp` | ✅ | Parameter hints |
| `textDocument/documentHighlight` | ✅ | Highlight occurrences |
| `textDocument/foldingRange` | ✅ | Code folding |
| `textDocument/selectionRange` | ✅ | Smart selection |
| `textDocument/documentLink` | ✅ | Clickable URLs |
| `workspace/symbol` | ✅ | Workspace search |

## 🎯 Completion Triggers

The language server provides intelligent completion in different contexts:

### Tag Context
Type any tag name to get HTML5 tag suggestions:
```htmlxify
di|  → suggests: div, dialog, details, dl, dt, dd...
```

### Attribute Context
Inside parentheses, get attribute suggestions:
```htmlxify
button(|  → suggests: type, name, value, disabled, ⚡-call, @-call...
```

### Special Attributes
HTMLXIFY special attributes for backend integration:
- `⚡-call` / `@-call` - Backend function calls
- `⚡-data` / `@-data` - Dynamic data binding

## 🐛 Troubleshooting

### Server not starting
1. Ensure Python 3.8+ is installed
2. Check if `htmlxify-lsp` is in PATH: `which htmlxify-lsp` or `where htmlxify-lsp`
3. Try running manually: `python -m language_server`

### No completions showing
1. Ensure the file has `.htmlx` or `.htmlxify` extension
2. Check your IDE's LSP logs for errors
3. Verify the server is connected (most IDEs show this in status bar)

### Diagnostics not updating
1. Save the file to trigger validation
2. Check if there are parse errors preventing full validation

## 📚 Architecture

```
language_server/
├── __init__.py      # Package init
├── __main__.py      # Entry point for python -m
├── server.py        # Main LSP server implementation
└── README.md        # This file
```

The server uses:
- **pygls** - Python Language Server Protocol implementation
- **lsprotocol** - LSP types and protocol definitions
- **htmlxify** - Core parser and validator

## 🤝 Contributing

Contributions are welcome! See the main [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines.

### Adding New Features

1. Add the feature handler in `server.py`
2. Register with `@server.feature(types.TEXT_DOCUMENT_...)`
3. Update this README with the new capability

## 📜 License

GPL-3.0 - See [LICENSE](../LICENSE)
