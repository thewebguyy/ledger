from db.session import engine
from db.base_class import Base
from core.models import Prompt, Execution # Ensure models are imported

def init_db():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialized.")
