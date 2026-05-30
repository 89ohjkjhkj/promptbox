<div align="center">

<h1>💧 PromptBox</h1>

<p><strong>Your local AI prompt manager — store, search, reuse, and share your best prompts from the terminal.</strong></p>

[![PyPI version](https://badge.fury.io/py/promptbox.svg)](https://badge.fury.io/py/promptbox)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/YOUR_USERNAME/promptbox?style=social)](https://github.com/YOUR_USERNAME/promptbox/stargazers)

```
pb add       →  save a prompt
pb list      →  browse your library
pb use abc1  →  fill variables + copy to clipboard
pb search    →  find anything instantly
```

</div>

---

## Why PromptBox?

You spend time crafting the perfect prompt. Then you lose it in a random Notes app, buried in a ChatGPT conversation, or forgotten entirely.

**PromptBox is a tiny local database for your prompts** — searchable, taggable, variable-aware, and completely offline.

No accounts. No cloud. No subscriptions. Just your prompts, always at your fingertips.

---

## Features

- 📁 **Local-first** — all data stored in `~/.promptbox/prompts.json`, no cloud required
- 🔍 **Instant search** — search by title, content, or tags
- 🧩 **Variable placeholders** — write `{{name}}` and get prompted to fill it at use-time
- 📋 **One-command copy** — `pb use <id>` fills variables and copies to clipboard automatically
- 🏷️ **Tags** — organize prompts by category (`coding`, `writing`, `marketing`, etc.)
- 📦 **Export / Import** — share your prompt library as a JSON file
- 🎨 **Beautiful terminal UI** — powered by [Rich](https://github.com/Textualize/rich)

---

## Installation

```bash
pip install promptbox
```

Or install from source:

```bash
git clone https://github.com/YOUR_USERNAME/promptbox
cd promptbox
pip install -e .
```

---

## Quick Start

### Add a prompt

```bash
pb add
# → Enter title: Code Review Assistant
# → Enter tags: coding,review
# → Type your prompt content, press Enter twice to finish
```

### List all prompts

```bash
pb list
```

```
╭─────────────────────────── 💧 PromptBox (3 prompts) ────────────────────────────╮
│  ID      Title                      Tags              Used  Updated    │
│  a1b2    Code Review Assistant      coding, review    12    2025-05-30 │
│  c3d4    Blog Post Writer           writing           5     2025-05-29 │
│  e5f6    SQL Query Optimizer        coding, sql       3     2025-05-28 │
╰──────────────────────────────────────────────────────────────────────────────────╯
```

### Use a prompt (with variable filling + clipboard copy)

```bash
pb use a1b2
```

```
This prompt has 2 variable(s):
  {{ language }}  → Python
  {{ focus }}     → performance

╭─── Code Review Assistant ───╮
│ Please review the following Python code...
╰─────────────────────────────╯

✓ Copied to clipboard!
```

### Search prompts

```bash
pb search "sql"
```

### Show full prompt

```bash
pb show e5f6
```

### Export / Import

```bash
pb export my_prompts.json
pb import my_prompts.json
```

---

## Variable Placeholders

Use `{{variable_name}}` in your prompt content. When you run `pb use <id>`, PromptBox will ask you to fill in each variable before copying.

**Example prompt:**

```
Write a {{tone}} email to {{recipient}} about {{topic}}.
Keep it under {{word_count}} words.
```

Running `pb use <id>` will prompt you for `tone`, `recipient`, `topic`, and `word_count` — then paste the filled version to your clipboard.

---

## Command Reference

| Command | Description |
|---|---|
| `pb add` | Add a new prompt |
| `pb list` | List all prompts |
| `pb list --tag coding` | Filter by tag |
| `pb use <id>` | Fill variables + copy to clipboard |
| `pb show <id>` | Show full prompt content |
| `pb search <query>` | Search by title, content, or tags |
| `pb delete <id>` | Delete a prompt |
| `pb export [path]` | Export to JSON file |
| `pb import <path>` | Import from JSON file |

---

## Roadmap

- [ ] Web UI (local server mode)
- [ ] Community prompt sharing (opt-in)
- [ ] Prompt versioning / history
- [ ] Sync via Git / S3 / Dropbox
- [ ] VSCode extension
- [ ] Raycast / Alfred plugin

---

## Contributing

PRs welcome! If you have a great prompt collection to share, open an issue — we're planning a community prompt library.

```bash
git clone https://github.com/YOUR_USERNAME/promptbox
cd promptbox
pip install -e ".[dev]"
```

---

## License

MIT — do whatever you want with it.

---

<div align="center">
  <sub>Made with 💧 by the open source community</sub>
</div>
