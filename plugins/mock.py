from plugins.base import BasePlugin
from typing import Any, Dict

class MockPlugin(BasePlugin):
    @property
    def name(self) -> str:
        return "mock"

    @property
    def version(self) -> str:
        return "1.0.0"

    def execute(self, template: str, input_data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
        # Simple string replacement for mock
        result = template
        for key, value in input_data.items():
            result = result.replace(f"{{{key}}}", str(value))
        return f"[MOCK] {result}"
