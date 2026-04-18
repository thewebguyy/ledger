import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from db.session import SessionLocal
from db.init_db import init_db
from use_cases.prompt_use_cases import PromptUseCases

def run_example():
    # Initialize DB (SQLite by default)
    init_db()
    
    db = SessionLocal()
    try:
        use_cases = PromptUseCases(db)
        
        # 1. Create a prompt
        print("Creating prompt...")
        prompt = use_cases.create_prompt(
            name="OSS_Greeting",
            template="Hello {name}, welcome to the OSS world!",
            provider="mock"
        )
        print(f"Created {prompt.name} version {prompt.version}")
        
        # 2. Run the prompt
        print("\nRunning prompt...")
        execution = use_cases.run_prompt("OSS_Greeting", {"name": "Contributor"})
        print(f"Result: {execution.output_data['result']}")
        print(f"Latency: {execution.latency:.4f}s")
        
        # 3. Create a new version
        print("\nCreating new version...")
        new_v = use_cases.create_prompt(
            name="OSS_Greeting",
            template="Hi {name}! Thanks for contributing to Ledger.",
            provider="mock"
        )
        print(f"Created {new_v.name} version {new_v.version}")
        
        # 4. Run latest
        print("\nRunning latest...")
        exec_latest = use_cases.run_prompt("OSS_Greeting", {"name": "Contributor"})
        print(f"Result: {exec_latest.output_data['result']}")
        
    finally:
        db.close()

if __name__ == "__main__":
    run_example()
