import time
import uuid
import structlog
from typing import Any, Dict, List
from sqlalchemy.orm import Session
from repository.prompt_repository import PromptRepository
from repository.execution_repository import ExecutionRepository
from plugins.registry import registry
from core.models import Prompt, Execution

logger = structlog.get_logger()

class PromptUseCases:
    def __init__(self, db: Session):
        self.db = db
        self.prompt_repo = PromptRepository(db)
        self.exec_repo = ExecutionRepository(db)

    def create_prompt(self, name: str, template: str, provider: str = "mock", parameters: Dict[str, Any] = None) -> Prompt:
        logger.info("Creating prompt", name=name, provider=provider)
        return self.prompt_repo.create(name, template, provider, parameters)

    def list_prompts(self) -> List[Prompt]:
        return self.prompt_repo.list()

    def run_prompt(self, prompt_name: str, input_data: Dict[str, Any], version: Optional[int] = None, use_cache: bool = True, max_retries: int = 3) -> Execution:
        prompt = self.prompt_repo.get_by_name(prompt_name, version=version)
        if not prompt:
            logger.error("Prompt not found", prompt_name=prompt_name, version=version)
            raise ValueError(f"Prompt '{prompt_name}' (version {version or 'latest'}) not found")

        # Correlation ID for logging lifecycle
        correlation_id = str(uuid.uuid4())
        log = logger.bind(correlation_id=correlation_id, prompt_name=prompt_name, version=prompt.version)
        log.info("Starting prompt execution")

        # Caching check
        exec_hash = self.exec_repo._generate_hash(prompt.id, input_data)
        if use_cache:
            existing = self.db.query(Execution).filter(
                Execution.hash == exec_hash, 
                Execution.status == "success"
            ).order_by(Execution.created_at.desc()).first()
            if existing:
                log.info("Cache hit", execution_id=existing.id)
                return existing

        plugin = registry.get(prompt.provider)
        
        retries = 0
        status = "failure"
        error_message = None
        output_data = None
        start_time = time.time()

        while retries <= max_retries:
            try:
                log.info("Attempting execution", attempt=retries + 1)
                result = plugin.execute(prompt.template, input_data, prompt.parameters)
                output_data = {"result": result}
                status = "success"
                break
            except Exception as e:
                retries += 1
                error_message = str(e)
                log.warning("Execution attempt failed", attempt=retries, error=error_message)
                if retries > max_retries:
                    log.error("All retries failed")
                else:
                    time.sleep(min(2 ** retries, 10)) # Exponential backoff
        
        latency = time.time() - start_time
        
        execution = self.exec_repo.log_execution(
            prompt_id=prompt.id,
            input_data=input_data,
            output_data=output_data,
            status=status,
            error_message=error_message,
            latency=latency
        )
        
        log.info("Execution finished", status=status, latency=latency)
        return execution

    def replay_execution(self, execution_id: int) -> Dict[str, Any]:
        execution = self.exec_repo.get_by_id(execution_id)
        if not execution:
            raise ValueError(f"Execution {execution_id} not found")

        prompt = self.prompt_repo.get_by_id(execution.prompt_id)
        if not prompt:
            raise ValueError(f"Prompt version {execution.prompt_id} not found for this execution")

        logger.info("Replaying execution", execution_id=execution_id, prompt_name=prompt.name, version=prompt.version)
        
        # Re-run the prompt with original input and specific version
        new_execution = self.run_prompt(prompt.name, execution.input_data, version=prompt.version)
        
        comparison = {
            "original_execution_id": execution_id,
            "new_execution_id": new_execution.id,
            "status_match": execution.status == new_execution.status,
            "output_match": execution.output_data == new_execution.output_data,
            "original_output": execution.output_data,
            "new_output": new_execution.output_data
        }
        
        return comparison

    def get_execution_logs(self) -> List[Execution]:
        return self.exec_repo.list()
