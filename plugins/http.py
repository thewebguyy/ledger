import httpx
from plugins.base import BasePlugin
from typing import Any, Dict
import structlog

logger = structlog.get_logger()

class HttpPlugin(BasePlugin):
    @property
    def name(self) -> str:
        return "http"

    @property
    def version(self) -> str:
        return "1.0.0"

    def execute(self, template: str, input_data: Dict[str, Any], parameters: Dict[str, Any]) -> str:
        url = template
        for key, value in input_data.items():
            url = url.replace(f"{{{key}}}", str(value))
            
        method = parameters.get("method", "GET").upper()
        headers = parameters.get("headers", {})
        payload = parameters.get("payload", {})
        
        logger.info("Executing HTTP request", url=url, method=method)
        
        with httpx.Client(timeout=10.0) as client:
            if method == "GET":
                response = client.get(url, headers=headers)
            elif method == "POST":
                response = client.post(url, headers=headers, json=payload)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
                
            response.raise_for_status()
            return response.text
