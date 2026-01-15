from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.orm import sessionmaker
import os

# Docker internal URL or local fallback
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://harvest:password@localhost:5432/harvestflow")

engine = create_engine(DATABASE_URL, echo=True)

def get_session():
    with Session(engine) as session:
        yield session

def init_db():
    SQLModel.metadata.create_all(engine)
