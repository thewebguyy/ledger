import pytest
import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from db.base_class import Base
from use_cases.prompt_use_cases import PromptUseCases

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_create_prompt_versioning(db):
    use_cases = PromptUseCases(db)
    p1 = use_cases.create_prompt(name="p", template="v1")
    assert p1.version == 1
    assert p1.is_latest == True
    
    p2 = use_cases.create_prompt(name="p", template="v2")
    assert p2.version == 2
    assert p2.is_latest == True
    assert p2.version_group_id == p1.version_group_id
    
    # Reload p1 to check is_latest
    db.refresh(p1)
    assert p1.is_latest == False

def test_run_prompt_with_version(db):
    use_cases = PromptUseCases(db)
    use_cases.create_prompt(name="p", template="v1")
    use_cases.create_prompt(name="p", template="v2")
    
    exec_latest = use_cases.run_prompt("p", {})
    assert exec_latest.output_data["result"] == "[MOCK] v2"
    
    exec_v1 = use_cases.run_prompt("p", {}, version=1)
    assert exec_v1.output_data["result"] == "[MOCK] v1"

def test_execution_caching(db):
    use_cases = PromptUseCases(db)
    use_cases.create_prompt(name="p", template="test")
    
    # First run
    exec1 = use_cases.run_prompt("p", {})
    # Second run should hit cache
    exec2 = use_cases.run_prompt("p", {})
    
    assert exec1.id == exec2.id
    
    # Running with different input should not hit cache
    exec3 = use_cases.run_prompt("p", {"x": 1})
    assert exec3.id != exec1.id

def test_execution_retry(db):
    use_cases = PromptUseCases(db)
    # Use a mock plugin that fails
    from plugins.registry import registry
    from plugins.base import BasePlugin
    
    class FailingPlugin(BasePlugin):
        name = "failer"
        version = "1.0.0"
        def execute(self, t, i, p): raise ValueError("Permanent failure")
        
    registry.register(FailingPlugin())
    
    use_cases.create_prompt(name="fail_prompt", template="test", provider="failer")
    
    start_time = time.time()
    execution = use_cases.run_prompt("fail_prompt", {}, max_retries=1)
    duration = time.time() - start_time
    
    assert execution.status == "failure"
    assert execution.error_message == "Permanent failure"
    # Should have waited at least 2 seconds (exponential backoff: 2**1)
    # Actually attempt 1: fail, wait 2^1=2s, attempt 2: fail, exit.
    # Wait, the code is: attempt 0, fail, retries=1, wait 2^1=2s, attempt 1, fail, retries=2, exit.
    # So it should take ~2 seconds.
    assert duration >= 2.0
