import hashlib
import json
from sqlalchemy.orm import Session
from core.models import Execution
from typing import List, Optional

class ExecutionRepository:
    def __init__(self, db: Session):
        self.db = db

    def _generate_hash(self, prompt_id: int, input_data: dict) -> str:
        data = {
            "prompt_id": prompt_id,
            "input_data": input_data
        }
        encoded = json.dumps(data, sort_keys=True).encode()
        return hashlib.sha256(encoded).hexdigest()

    def log_execution(self, prompt_id: int, input_data: dict, output_data: dict = None, status: str = "success", error_message: str = None, latency: float = None) -> Execution:
        exec_hash = self._generate_hash(prompt_id, input_data)
        
        db_execution = Execution(
            prompt_id=prompt_id,
            input_data=input_data,
            output_data=output_data,
            status=status,
            error_message=error_message,
            latency=latency,
            hash=exec_hash
        )
        self.db.add(db_execution)
        self.db.commit()
        self.db.refresh(db_execution)
        return db_execution

    def get_by_id(self, execution_id: int) -> Optional[Execution]:
        return self.db.query(Execution).filter(Execution.id == execution_id).first()

    def get_by_prompt(self, prompt_id: int) -> List[Execution]:
        return self.db.query(Execution).filter(Execution.prompt_id == prompt_id).all()

    def list(self, skip: int = 0, limit: int = 100) -> List[Execution]:
        return self.db.query(Execution).order_by(Execution.created_at.desc()).offset(skip).limit(limit).all()
