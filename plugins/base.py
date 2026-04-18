from abc import ABC, abstractmethod
from typing import Any, Dict

class BasePlugin(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        pass

    @property
    def supports_streaming(self) -> bool:
        return False

    @abstractmethod
    def execute(self, template: str, input_data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
        pass
