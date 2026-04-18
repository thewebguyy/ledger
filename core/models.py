from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from db.base_class import Base

class Prompt(Base):
    id = Column(Integer, primary_key=True, index=True)
    version_group_id = Column(String, index=True, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    name = Column(String, index=True, nullable=False)
    template = Column(Text, nullable=False)
    provider = Column(String, default="mock")
    parameters = Column(JSON, default={})
    is_latest = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    executions = relationship("Execution", back_populates="prompt", cascade="all, delete-orphan")

class Execution(Base):
    id = Column(Integer, primary_key=True, index=True)
    prompt_id = Column(Integer, ForeignKey("prompt.id"), nullable=False)
    input_data = Column(JSON, default={})
    output_data = Column(JSON, nullable=True)
    status = Column(String, index=True) # success, failure
    error_message = Column(String, nullable=True)
    latency = Column(Float, nullable=True)
    hash = Column(String, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    prompt = relationship("Prompt", back_populates="executions")
