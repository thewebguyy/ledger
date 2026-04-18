import uuid
from sqlalchemy.orm import Session
from sqlalchemy import desc
from core.models import Prompt
from typing import List, Optional

class PromptRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str, template: str, provider: str = "mock", parameters: dict = None) -> Prompt:
        # Check if prompt with this name already exists
        existing_latest = self.db.query(Prompt).filter(
            Prompt.name == name, 
            Prompt.is_latest == True
        ).first()

        if existing_latest:
            # Increment version
            version_group_id = existing_latest.version_group_id
            version = existing_latest.version + 1
            # Mark previous as not latest
            existing_latest.is_latest = False
        else:
            # New prompt group
            version_group_id = str(uuid.uuid4())
            version = 1

        db_prompt = Prompt(
            version_group_id=version_group_id,
            version=version,
            name=name,
            template=template,
            provider=provider,
            parameters=parameters or {},
            is_latest=True
        )
        self.db.add(db_prompt)
        self.db.commit()
        self.db.refresh(db_prompt)
        return db_prompt

    def get_by_id(self, prompt_id: int) -> Optional[Prompt]:
        return self.db.query(Prompt).filter(Prompt.id == prompt_id).first()

    def get_by_name(self, name: str, version: Optional[int] = None) -> Optional[Prompt]:
        query = self.db.query(Prompt).filter(Prompt.name == name)
        if version:
            query = query.filter(Prompt.version == version)
        else:
            query = query.filter(Prompt.is_latest == True)
        return query.first()

    def list(self, skip: int = 0, limit: int = 100, only_latest: bool = True) -> List[Prompt]:
        query = self.db.query(Prompt)
        if only_latest:
            query = query.filter(Prompt.is_latest == True)
        return query.order_by(desc(Prompt.created_at)).offset(skip).limit(limit).all()

    def delete(self, prompt_id: int) -> bool:
        db_prompt = self.get_by_id(prompt_id)
        if db_prompt:
            # If we delete the latest, we should ideally mark the previous as latest, 
            # but usually in versioned systems we just delete the specific record or the whole group.
            # For simplicity, we'll just delete the record.
            self.db.delete(db_prompt)
            self.db.commit()
            return True
        return False
