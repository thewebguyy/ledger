import os
import json
from pathlib import Path
from typing import Any, Dict, Optional

class ConfigManager:
    def __init__(self):
        self.config_dir = Path.home() / ".ledger"
        self.config_file = self.config_dir / "config.json"
        self._ensure_config_exists()

    def _ensure_config_exists(self):
        if not self.config_dir.exists():
            self.config_dir.mkdir(parents=True)
        if not self.config_file.exists():
            self.save_config({})

    def load_config(self) -> Dict[str, Any]:
        try:
            with open(self.config_file, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def save_config(self, config: Dict[str, Any]):
        with open(self.config_file, "w") as f:
            json.dump(config, f, indent=2)

    def set(self, key: str, value: Any):
        config = self.load_config()
        # Handle nested keys like openai.api_key
        parts = key.split(".")
        current = config
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        current[parts[-1]] = value
        self.save_config(config)
        
        # Also set as env var for current session if possible
        os.environ[key.upper().replace(".", "_")] = str(value)

    def get(self, key: str) -> Optional[Any]:
        config = self.load_config()
        parts = key.split(".")
        current = config
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return os.getenv(key.upper().replace(".", "_"))
        return current

config_manager = ConfigManager()
