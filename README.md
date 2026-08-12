<div align="center">

# 🗃️ PromptStash

**Your Personal AI Prompt Library — Organize, Search, and Reuse Prompts Across AI Coding Agents**

[![PyPI version](https://img.shields.io/pypi/v/promptstash.svg)](https://pypi.org/project/promptstash/)
[![Python versions](https://img.shields.io/pypi/pyversions/promptstash.svg)](https://pypi.org/project/promptstash/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/promptstash/promptstash.svg?style=social)](https://github.com/promptstash/promptstash)

</div>

PromptStash is a lightweight CLI tool and Python library for managing your collection of AI prompts and context snippets. Built for developers working with multiple AI agents and assistants, it ensures you always have your best prompts at your fingertips.

---

## ✨ Features

- 📚 **Smart Storage**: Organize your prompts with tags, categories, and titles.
- 🔍 **Fuzzy Search**: Find the right prompt instantly across your entire library using advanced search and relevance scoring.
- 🧩 **Template Variables**: Supercharge your prompts with `{{placeholders}}` for dynamic content generation.
- 📦 **Import & Export**: Easily share your prompt collections in YAML, JSON, or Markdown formats.
- 🤖 **MCP Server Mode**: First-class integration with AI agents through the Model Context Protocol (MCP).
- 💻 **Beautiful CLI**: A rich, colorful terminal interface powered by `rich` and `click`.
- 🔄 **Cross-Tool Compatible**: Write once, use everywhere (Codex, Claude Code, Cursor, Windsurf, GitHub Copilot).

---

## 🚀 Quick Start

Get up and running with PromptStash in seconds:

```bash
# 1. Install PromptStash
pip install promptstash

# 2. Initialize your local prompt library
promptstash init

# 3. Add your first prompt
promptstash add --title 'Debug Helper' --content 'Analyze this error: {{error}}' --category debugging --tags python,debug

# 4. Search for your prompt
promptstash search 'debug'

# 5. Use your prompt with a variable
promptstash use debug-helper --var error='TypeError: NoneType'
```

---

## 📦 Installation

### From PyPI (Recommended)
```bash
pip install promptstash
```

### With MCP Support
If you want to use PromptStash as an MCP server with your AI agents:
```bash
pip install promptstash[mcp]
```

### From Source
```bash
git clone https://github.com/promptstash/promptstash.git
cd promptstash
pip install -e .
```

---

## 📖 Usage Guide

### Adding Prompts
You can add prompts directly from the CLI or from files.
```bash
promptstash add --title "Code Review" \
  --description "Perform a thorough code review focusing on performance and security." \
  --category "review" \
  --tags "code,security" \
  --content "Review the following code:\n\n{{code}}\n\nFocus on: {{focus_areas}}"
```

### Searching Prompts
Find prompts by keywords, tags, or categories.
```bash
# Broad search
promptstash search "review code"

# Filter by category
promptstash search --category "debugging"

# Filter by tags
promptstash search --tags "python,async"
```

### Using Templates
Render your stored prompts by filling in the defined variables.
```bash
promptstash use code-review --var focus_areas="concurrency, performance" > rendered_prompt.txt
```

### Import and Export
Share collections of prompts with your team.
```bash
# Export all debugging prompts to a YAML file
promptstash export my_debug_prompts.yaml --category "debugging"

# Import a prompt collection
promptstash import team_prompts.json
```

### MCP Server Mode
Start PromptStash as an MCP server so your favorite AI coding agents can interact with your library directly.
```bash
promptstash mcp start
```

---

## 🛠️ CLI Reference

| Command | Description |
| :--- | :--- |
| `promptstash init` | Initialize the prompt stash configuration and database |
| `promptstash add` | Add a new prompt to the stash |
| `promptstash edit` | Edit an existing prompt |
| `promptstash delete`| Delete a prompt by ID or Title |
| `promptstash list` | List all available prompts |
| `promptstash search`| Search prompts using keywords, categories, or tags |
| `promptstash use` | Render a prompt and inject variables |
| `promptstash export`| Export prompts to YAML/JSON/MD |
| `promptstash import`| Import prompts from a file |
| `promptstash mcp` | Manage the MCP server connection |

---

## ⚙️ Configuration

PromptStash stores its configuration and your local prompt database in your user home directory: `~/.promptstash/`.

- `config.toml` - Global settings, default formats, and MCP configurations.
- `prompts.db` - Your prompt library database (SQLite).
- `logs/` - Log files and troubleshooting data.

---

## 🤔 Why PromptStash?

As developers increasingly rely on tools like Cursor, Claude Code, GitHub Copilot, and various local LLMs, a common problem arises: **prompt fragmentation**. 

You create an incredible prompt for Rust refactoring in Cursor, but when you switch to Claude Code next week, that prompt is buried in your chat history. You write a brilliant system instruction for API design, but it's lost in a scratchpad file.

PromptStash solves this by providing a **centralized, tool-agnostic library** for your most valuable AI interactions. By organizing, templating, and exposing your prompts via MCP, your AI knowledge base travels with you, accelerating your workflows across every AI tool you use.

---

## 🤝 Contributing

We welcome contributions from the community! Check out our [Contributing Guide](CONTRIBUTING.md) to learn how to get involved.

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
