from plugins.registry import registry

# Auto-discover plugins
registry.discover_plugins()

__all__ = ["registry"]
