from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from db.session import get_db
from use_cases.prompt_use_cases import PromptUseCases
from schemas.prompt_schemas import PromptCreate, PromptResponse, ExecutionResponse, RunPromptRequest
from core.config import settings

app = FastAPI(title=settings.PROJECT_NAME, version=settings.VERSION)

@app.post("/prompts", response_model=PromptResponse)
def create_prompt(prompt: PromptCreate, db: Session = Depends(get_db)):
    use_cases = PromptUseCases(db)
    return use_cases.create_prompt(
        name=prompt.name,
        template=prompt.template,
        provider=prompt.provider,
        parameters=prompt.parameters
    )

@app.get("/prompts", response_model=List[PromptResponse])
def list_prompts(db: Session = Depends(get_db)):
    use_cases = PromptUseCases(db)
    return use_cases.list_prompts()

@app.post("/prompts/{prompt_name}/run", response_model=ExecutionResponse)
def run_prompt(prompt_name: str, request: RunPromptRequest, db: Session = Depends(get_db)):
    use_cases = PromptUseCases(db)
    try:
        return use_cases.run_prompt(prompt_name, request.input_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/executions", response_model=List[ExecutionResponse])
def list_executions(db: Session = Depends(get_db)):
    use_cases = PromptUseCases(db)
    return use_cases.get_execution_logs()

@app.get("/health")
def health():
    return {"status": "healthy"}
