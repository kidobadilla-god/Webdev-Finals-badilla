"""Database setup (SQLite file next to the backend folder)."""
from pathlib import Path
from sqlmodel import SQLModel, Session, create_engine

DB_FILE = Path(__file__).resolve().parent.parent / "unreneseen.db"
engine = create_engine(f"sqlite:///{DB_FILE}", connect_args={"check_same_thread": False})


def create_db():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
