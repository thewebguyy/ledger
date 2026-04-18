# Plugin Developer Guide

Ledger makes it easy to add new execution engines via its plugin system.

## How to Build a Plugin

1. **Create a new file** in the `plugins/` directory (e.g., `plugins/my_custom_plugin.py`).
2. **Inherit** from `BasePlugin`.
3. **Implement** the required properties and methods:
    - `name`: Unique identifier (e.g., "anthropic").
    - `version`: Version string.
    - `execute`: Logic to process the template and input.

### Example

```python
from plugins.base import BasePlugin
from typing import Any, Dict

class MyPlugin(BasePlugin):
    @property
    def name(self) -> str:
        return "upper"

    @property
    def version(self) -> str:
        return "1.0.0"

    def execute(self, template: str, input_data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
        result = template
        for key, value in input_data.items():
            result = result.replace(f"{{{key}}}", str(value))
        return result.upper()
```

## Auto-Discovery
Ledger automatically discovers any class that inherits from `BasePlugin` inside the `plugins/` directory. No manual registration is required!

## Metadata
- `supports_streaming`: Override this property if your plugin supports token-by-token streaming (future feature).
