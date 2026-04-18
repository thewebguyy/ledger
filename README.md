# ⚖️ Ledger

[![Tests](https://img.shields.io/github/actions/workflow/status/pstma/ledger/ci.yml?branch=main)](https://github.com/pstma/ledger/actions)
[![License](https://img.shields.io/github/license/pstma/ledger)](https://github.com/pstma/ledger/blob/main/LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

**Ledger** is a production-grade, version-controlled prompt management system with an immutable execution ledger. It decouples prompt engineering from application code, providing a deterministic way to manage, execute, and replay LLM interactions.

## 🚀 Why Ledger?

Managing prompts in code is messy. Managing them in spreadsheets is worse. Ledger provides:
- **Versioning**: Never lose a prompt iteration. Auto-incrementing versions with `is_latest` tracking.
- **Immutability**: Every execution is hashed and stored forever. Perfect for audits and debugging.
- **Deterministic Replays**: Re-run any historical execution with the exact same input and prompt version.
- **Plugin System**: 100% extensible. Add support for new providers in minutes.

### ⚔️ Comparison

| Feature | Ledger | Langfuse | Promptfoo | Agenta |
| :--- | :---: | :---: | :---: | :---: |
| **Immutable Logs** | ✅ | ✅ | ❌ | ✅ |
| **Deterministic Replay** | ✅ | ❌ | ✅ | ❌ |
| **Local-First CLI** | ✅ | ❌ | ✅ | ❌ |
| **Auto-Discovery Plugins**| ✅ | ❌ | ❌ | ❌ |
| **Self-Hosted** | ✅ | ✅ | ✅ | ✅ |

## ⚡ Quickstart (60s)

```bash
# Install
pip install -r requirements.txt

# Init DB
python -m db.init_db

# Create a prompt
python cli/main.py create-prompt "Greet" "Hello {name}!" --provider "mock"

# Run it
python cli/main.py run "Greet" --input '{"name": "World"}'
```

## 🛠 Architecture

```text
    ┌──────────┐      ┌──────────┐      ┌──────────────┐
    │  CLI/API │─────▶│ Use Cases│─────▶│ Plugin System│
    └──────────┘      └──────────┘      └──────────────┘
          │                 │                  │
          ▼                 ▼                  ▼
    ┌──────────┐      ┌──────────┐      ┌──────────────┐
    │  Schemas │      │ Repos    │      │ Models (DB)  │
    └──────────┘      └──────────┘      └──────────────┘
```

## 🔌 Plugin System

Ledger is built for extensibility. Any class in `plugins/` inheriting from `BasePlugin` is automatically discovered.

### Build your first plugin in 2 minutes:
```python
from plugins.base import BasePlugin

class MyPlugin(BasePlugin):
    name = "custom"
    version = "1.0.0"
    
    def execute(self, template, input_data, parameters):
        return f"[CUSTOM] {template.format(**input_data)}"
```

## 🤝 Contribution

We love contributors! Check out our [Good First Issues](.github/ISSUES.md) and our [Contribution Guide](docs/first_contribution.md).

## 📄 License
MIT © Ledger Team
