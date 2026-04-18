import os
from openai import OpenAI
from plugins.base import BasePlugin
from typing import Any, Dict
import structlog

logger = structlog.get_logger()

class OpenAIPlugin(BasePlugin):
    @property
    def name(self) -> str:
        return "openai"

    @property
    def version(self) -> str:
        return "1.0.0"

    def execute(self, template: str, input_data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API key not found. Run: ledger config set openai.api_key=YOUR_KEY")

        client = OpenAI(api_key=api_key)
        
        prompt = template
        for key, value in input_data.items():
            prompt = prompt.replace(f"{{{key}}}", str(value))

        model = parameters.get("model", "gpt-3.5-turbo")
        
        logger.info("Calling OpenAI API", model=model)
        
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return response.choices[0].message.content
