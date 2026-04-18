import os
from anthropic import Anthropic
from plugins.base import BasePlugin
from typing import Any, Dict
import structlog

logger = structlog.get_logger()

class AnthropicPlugin(BasePlugin):
    @property
    def name(self) -> str:
        return "anthropic"

    @property
    def version(self) -> str:
        return "1.0.0"

    def execute(self, template: str, input_data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("Anthropic API key not found. Run: ledger config set anthropic.api_key=YOUR_KEY")

        client = Anthropic(api_key=api_key)
        
        prompt = template
        for key, value in input_data.items():
            prompt = prompt.replace(f"{{{key}}}", str(value))

        model = parameters.get("model", "claude-3-haiku-20240307")
        
        logger.info("Calling Anthropic API", model=model)
        
        message = client.messages.create(
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
            model=model,
        )
        
        return message.content[0].text
