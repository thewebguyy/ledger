from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime

class PromptBase(BaseModel):
    name: str
    template: str
    provider: str = "mock"
    parameters: Dict[str, Any] = {}

class PromptCreate(PromptBase):
    pass

class PromptUpdate(PromptBase):
    name: Optional[str] = None
    template: Optional[str] = None

class PromptResponse(PromptBase):
    id: int
    version_group_id: str
    version: int
    is_latest: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ExecutionResponse(BaseModel):
    id: int
    prompt_id: int
    input_data: Dict[str, Any]
    output_data: Optional[Dict[str, Any]]
    status: str
    error_message: Optional[str]
    latency: Optional[float]
    hash: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class RunPromptRequest(BaseModel):
    input_data: Dict[str, Any] = {}
