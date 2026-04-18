import importlib
import pkgutil
import inspect
from typing import Dict, Type
from plugins.base import BasePlugin

class PluginRegistry:
    def __init__(self):
        self._plugins: Dict[str, BasePlugin] = {}

    def register(self, plugin: BasePlugin):
        self._plugins[plugin.name] = plugin

    def get(self, name: str) -> BasePlugin:
        plugin = self._plugins.get(name)
        if not plugin:
            raise ValueError(f"Plugin '{name}' not found")
        return plugin

    def list_plugins(self) -> list[str]:
        return list(self._plugins.keys())

    def discover_plugins(self):
        # Discover from core plugins/ directory
        self._discover_from_package("plugins")
        # Discover from official plugins_official/ directory
        self._discover_from_path("plugins_official", "plugins_official")

    def _discover_from_package(self, package_name: str):
        try:
            package = importlib.import_module(package_name)
            for _, module_name, is_pkg in pkgutil.iter_modules(package.__path__):
                if is_pkg:
                    # Recursive discovery for nested plugin folders
                    self._discover_from_package(f"{package_name}.{module_name}")
                    continue
                
                full_module_name = f"{package_name}.{module_name}"
                self._load_from_module(full_module_name)
        except ImportError:
            pass

    def _discover_from_path(self, path: str, package_prefix: str):
        import os
        if not os.path.exists(path):
            return
            
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            if os.path.isdir(item_path):
                # Check for module file inside folder
                for subitem in os.listdir(item_path):
                    if subitem.endswith(".py") and subitem != "__init__.py":
                        module_name = f"{package_prefix}.{item}.{subitem[:-3]}"
                        self._load_from_module(module_name)
            elif item.endswith(".py") and item != "__init__.py":
                module_name = f"{package_prefix}.{item[:-3]}"
                self._load_from_module(module_name)

    def _load_from_module(self, module_name: str):
        try:
            module = importlib.import_module(module_name)
            for name, obj in inspect.getmembers(module):
                if inspect.isclass(obj) and issubclass(obj, BasePlugin) and obj is not BasePlugin:
                    try:
                        plugin_instance = obj()
                        self.register(plugin_instance)
                    except Exception as e:
                        # Log error but continue
                        pass
        except Exception:
            pass

registry = PluginRegistry()
